"""Day 9 reviewed baseline gate for complete, scoped custom-rule scans."""

import argparse
import json
from pathlib import Path

from .reporting import clean_path, read_manifest


def evaluate(policy_path: Path, manifest_path: Path) -> list[str]:
    policy = json.loads(policy_path.read_text())
    if policy.get("schema_version") != 1 or not policy.get("required"):
        raise ValueError("Invalid Day 9 policy")
    runs = {run.identity: run for run in read_manifest(manifest_path)}
    failures = []
    for requirement in policy["required"]:
        identity = tuple(requirement[field] for field in ("target", "scanner", "scope", "config"))
        label = "/".join(identity)
        run = runs.get(identity)
        if run is None:
            failures.append(f"{label}: required run missing")
            continue
        if not run.usable:
            failures.append(f"{label}: run incomplete or report unusable")
            continue
        report_path = (manifest_path.parent / run.path).resolve()
        report = json.loads(report_path.read_text())
        scanned = {clean_path(path) for path in report.get("paths", {}).get("scanned", [])}
        missing = set(requirement["expected_files"]) - scanned
        if missing:
            failures.append(f"{label}: expected files not scanned: {', '.join(sorted(missing))}")
        accepted = set(requirement["accepted_keys"])
        for item in run.candidates:
            if item.key not in accepted:
                failures.append(f"{label}: new candidate {item.rule} at {item.location}")
    return failures


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Block new scoped custom-rule candidates or incomplete scans")
    parser.add_argument("--policy", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args(argv)
    failures = evaluate(args.policy, args.manifest)
    if failures:
        for failure in failures:
            print(f"BLOCK: {failure}")
        return 1
    print("PASS: required scoped scans completed with no new custom-rule candidates")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
