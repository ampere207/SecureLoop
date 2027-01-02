"""Create bounded ZAP plans and publish only counts and coverage metadata."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from secureloop.reporting import read_manifest


SOURCES = {
    "juice-shop": "8dfeaf9f921a5c72a56669a77cadfa534c8b68c6",
    "crapi": "12bb338f43de43257d51d3186dbefa5e49c22826",
}


def write_zap_plan(root: Path, target: str) -> None:
    ports = {"juice-shop": 3000, "crapi": 8888}
    if target not in ports:
        raise ValueError("Unknown local training target")
    url = f"http://127.0.0.1:{ports[target]}/"
    report = f"{target}-zap.json"
    plan = f'''env:
  contexts:
    - name: secureloop-{target}
      urls: ["{url}"]
      includePaths: ['http://127\\.0\\.0\\.1:{ports[target]}/.*']
jobs:
  - type: requestor
    requests:
      - url: "{url}"
        method: GET
        responseCode: 200
  - type: passiveScan-wait
  - type: report
    parameters:
      template: traditional-json
      reportDir: /zap/wrk
      reportFile: {report}
'''
    (root / f"{target}-zap-plan.yaml").write_text(plan)


def create_manifest(root: Path) -> Path:
    reports = []
    for target in SOURCES:
        reports.append({"target": target, "scanner": "semgrep",
                        "scope": "selected-remediation-files", "config": "day6-custom",
                        "status": "complete", "version": "1.190.0",
                        "path": f"{target}-semgrep.json"})
        reports.append({"target": target, "scanner": "gitleaks",
                        "scope": "fixed-fork-directory", "config": "default-v8.26.0",
                        "status": "complete", "version": "8.26.0",
                        "note": "directory scan, not history", "path": f"{target}-gitleaks.json"})
        trivy_path = root / f"{target}-trivy.json"
        try:
            trivy_data = json.loads(trivy_path.read_text())
            trivy_status = "complete" if trivy_data.get("Results") else "limited"
        except (OSError, ValueError):
            trivy_status = "failed"
        reports.append({"target": target, "scanner": "trivy",
                        "scope": "fixed-fork-filesystem", "config": "vuln-v0.76.2",
                        "status": trivy_status, "version": "0.76.2",
                        "note": "lockfile coverage varies by target", "path": f"{target}-trivy.json"})
        reports.append({"target": target, "scanner": "zap",
                        "scope": "loopback-root-passive", "config": "requestor-only",
                        "status": "complete", "version": "recorded-in-run",
                        "note": "one GET root request, no spider or active scan",
                        "path": f"{target}-zap.json"})
    manifest = root / "manifest.json"
    manifest.write_text(json.dumps({"schema_version": 1, "reports": reports}, indent=2) + "\n")
    return manifest


def write_summary(root: Path, manifest: Path) -> None:
    runs = read_manifest(manifest)
    lines = ["# Day 9 manual assessment", "",
             f"Run time: {datetime.now(timezone.utc).isoformat(timespec='seconds')}", "",
             "Targets: operator-owned, pinned Juice Shop and crAPI forks. Runtime requests stayed on runner loopback.", "",
             "| Target | Source commit | Scanner | Scope | Status | Candidates |",
             "| --- | --- | --- | --- | --- | ---: |"]
    for run in runs:
        status = "unusable report" if run.error else run.status
        lines.append(f"| {run.target} | `{SOURCES[run.target][:12]}` | {run.scanner} | {run.scope} | {status} | {len(run.candidates)} |")
    lines += ["", "Candidate counts are scanner observations, not validated vulnerabilities.",
              "Trivy filesystem coverage depends on resolved manifests; `limited` means no vulnerability Results were returned.",
              "ZAP used one explicit root request per target, then passive processing. No authenticated API or active DAST coverage is claimed.",
              "Raw Gitleaks, Trivy, Semgrep, and ZAP JSON remains on the ephemeral runner and is not uploaded.", ""]
    (root / "summary.md").write_text("\n".join(lines))


def validate(manifest: Path) -> list[str]:
    failures = []
    for run in read_manifest(manifest):
        if run.error or run.status == "failed":
            failures.append(f"{run.target}/{run.scanner}: missing, failed, or unusable report")
    return failures


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["plan", "summarize", "validate"])
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--target", choices=list(SOURCES))
    args = parser.parse_args(argv)
    args.root.mkdir(parents=True, exist_ok=True)
    if args.command == "plan":
        if not args.target:
            parser.error("--target required for plan")
        write_zap_plan(args.root, args.target)
    elif args.command == "summarize":
        write_summary(args.root, create_manifest(args.root))
    else:
        failures = validate(args.root / "manifest.json")
        for failure in failures:
            print(f"BLOCK: {failure}")
        if failures:
            return 1
        print("PASS: required scanner reports are usable; limited Trivy coverage is recorded")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
