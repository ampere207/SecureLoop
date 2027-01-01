"""Collect bounded active ZAP baselines for the two local training targets."""

import argparse
import http.client
import json
import secrets
import subprocess
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


def note(message):
    print(f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} {message}", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("app", choices=["juice-shop", "crapi"])
    parser.add_argument("--minutes", type=int, default=30)
    args = parser.parse_args()
    if not 1 <= args.minutes <= 60:
        parser.error("minutes must be between 1 and 60")

    target = "http://127.0.0.1:3000" if args.app == "juice-shop" else "http://127.0.0.1:8888"
    port = 8091 if args.app == "juice-shop" else 8092
    api_base = f"http://127.0.0.1:{port}"
    api_key = secrets.token_hex(24)
    output_dir = Path("reports/raw/baseline") / args.app
    output_dir.mkdir(parents=True, exist_ok=True)
    report_path = output_dir / "zap-active-api.json"
    status_path = output_dir / "zap-active-api-status.json"
    log_handle = (output_dir / "zap-active-api.log").open("w")
    process = subprocess.Popen(
        ["zaproxy", "-daemon", "-host", "127.0.0.1", "-port", str(port),
         "-dir", f"/tmp/secureloop-zap-full-{args.app}",
         "-config", f"api.key={api_key}"],
        stdout=log_handle, stderr=subprocess.STDOUT,
    )

    def api(path, timeout=30, **params):
        params["apikey"] = api_key
        url = api_base + path + "?" + urllib.parse.urlencode(params)
        with urllib.request.urlopen(url, timeout=timeout) as response:
            return response.read()

    metadata = {"application": args.app, "target": target, "duration_limit_minutes": args.minutes,
                "authentication": "none", "started_at_utc": datetime.now(timezone.utc).isoformat(),
                "status": "running"}
    try:
        note(f"Starting ZAP for {args.app}")
        for _ in range(90):
            try:
                version = json.loads(api("/JSON/core/view/version/", timeout=3))["version"]
                metadata["zap_version"] = version
                break
            except Exception:
                if process.poll() is not None:
                    raise RuntimeError("ZAP exited during startup")
                time.sleep(2)
        else:
            raise RuntimeError("ZAP API did not become ready")
        note(f"ZAP {version} ready")

        proxy = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
        proxy.request("GET", target)
        response = proxy.getresponse()
        metadata["initial_http_status"] = response.status
        response.read()
        proxy.close()
        if response.status != 200:
            raise RuntimeError(f"Target returned HTTP {response.status}")
        note(f"Target returned HTTP {response.status} through ZAP")

        if args.app == "juice-shop":
            spider_id = json.loads(api("/JSON/spider/action/scan/", url=target,
                                       recurse="true"))["scan"]
            note(f"Spider started, ID {spider_id}")
            spider_deadline = time.monotonic() + 180
            while time.monotonic() < spider_deadline:
                spider_status = json.loads(api("/JSON/spider/view/status/", scanId=spider_id))["status"]
                if spider_status == "100":
                    break
                time.sleep(5)
            if spider_status != "100":
                api("/JSON/spider/action/stop/", scanId=spider_id)
            metadata["spider_progress_percent"] = int(spider_status)
            note(f"Spider finished at {spider_status}%")
        else:
            specification = Path.home() / "secureloop-targets/crAPI/openapi-spec/crapi-openapi-spec.json"
            api("/JSON/openapi/action/importFile/", timeout=120,
                file=str(specification), target=target)
            metadata["openapi_file"] = str(specification)
            note("Imported local OpenAPI definition")

        # The DOM XSS rule needs a working browser, which is unavailable in this WSL lab.
        api("/JSON/ascan/action/disableScanners/", ids="40026")
        metadata["excluded_active_rule_ids"] = [40026]
        note("Disabled browser-dependent DOM XSS rule 40026")

        scan_id = json.loads(api("/JSON/ascan/action/scan/", timeout=120,
                                 url=target, recurse="true", inScopeOnly="false"))["scan"]
        metadata["scan_id"] = scan_id
        note(f"Active scan started, ID {scan_id}")
        deadline = time.monotonic() + args.minutes * 60
        progress = 0
        while time.monotonic() < deadline:
            progress = int(json.loads(api("/JSON/ascan/view/status/", scanId=scan_id))["status"])
            note(f"Active scan progress {progress}%")
            if progress == 100:
                break
            time.sleep(30)
        metadata["active_progress_percent"] = progress
        if progress < 100:
            note("Time limit reached. Stopping scan before report export")
            api("/JSON/ascan/action/stop/", timeout=60, scanId=scan_id)
            metadata["status"] = "stopped_at_limit"
        else:
            metadata["status"] = "completed"

        report = api("/OTHER/core/other/jsonreport/", timeout=180)
        parsed = json.loads(report)
        if not parsed.get("site"):
            raise RuntimeError("ZAP returned a report without a site")
        report_path.write_bytes(report)
        metadata["report"] = str(report_path)
        metadata["alert_categories"] = sum(len(site.get("alerts", [])) for site in parsed["site"])
        note(f"Saved {report_path} with {metadata['alert_categories']} alert categories")
    except Exception as error:
        metadata["status"] = "failed"
        metadata["error"] = str(error)
        note(f"Scan failed: {error}")
        raise
    finally:
        metadata["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
        status_path.write_text(json.dumps(metadata, indent=2) + "\n")
        try:
            api("/JSON/core/action/shutdown/", timeout=5)
        except Exception:
            pass
        try:
            process.wait(timeout=15)
        except subprocess.TimeoutExpired:
            process.terminate()
            process.wait(timeout=10)
        log_handle.close()


if __name__ == "__main__":
    main()
