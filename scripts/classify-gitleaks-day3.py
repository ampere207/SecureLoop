"""Classify the pinned, redacted Gitleaks history reports for Day 3.

Only report metadata is exported. Match and Secret are never written.
"""

import csv
import json
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TARGETS = Path.home() / "secureloop-targets"
OUTPUT = ROOT / "reports/day-3-gitleaks-triage.csv"
PINS = {
    "juice-shop": "266448aba68cd8ba5915f526a128da4fa7bc3f9f",
    "crapi": "700f03d12a392d9e408260b4beae72ed02a4a1a4",
}


def classify(app, item):
    path = item["File"]
    rule = item["RuleID"]
    if app == "juice-shop":
        if path == ".travis.yml":
            return "historical-external-token", "Needs owner confirmation", "Historical Code Climate integration; current validity and revocation cannot be established locally"
        if rule == "private-key":
            if path == "lib/insecurity.js":
                return "application-signing-key", "Linked SL-008", "Historical compiled copy of the source-embedded JWT signing key"
            if path.endswith("networking.tf"):
                return "seeded-challenge-key", "Reviewed training material", "Marked iacLeakedKeyChallenge in the pinned Terraform source"
            return "synthetic-passkey-fixture", "Reviewed training material", "Passkey test credential fixture"
        if rule == "jwt":
            return "synthetic-jwt-fixture", "Reviewed training material", "JWT in test or specification path"
        if path == "frontend/src/app/faucet/faucet.component.ts":
            return "non-secret-address", "False positive", "Public token contract address, not an API credential"
        if path == "frontend/src/app/manage-passkeys/passkey-providers.ts":
            return "non-secret-provider-label", "False positive", "Passkey provider display metadata"
        if path.startswith("test/") or path.startswith("cypress/") or path.endswith(".spec.ts"):
            return "synthetic-test-credential", "Reviewed training material", "Test fixture or assertion in the training application"
        if path.startswith(("data/", "routes/")) or path == "server.js":
            return "seeded-demo-credential", "Reviewed training material", "Seeded user, challenge, or demo application value"
        raise ValueError(f"Unreviewed rule/path: {app} {rule} {path}")
    if rule == "jwt":
        return "public-postman-jwt", "Reviewed training material", "Bearer token stored in bundled Postman training collection; avoid reuse outside the lab"
    if rule == "private-key":
        return "public-demo-tls-key", "Reviewed training material", "TLS private key shipped in the public training source; do not reuse for a trusted deployment"
    raise ValueError(f"Unreviewed rule/path: {app} {rule} {path}")


def main():
    rows = []
    for app, checkout in (("juice-shop", "juice-shop"), ("crapi", "crAPI")):
        source = ROOT / "reports/raw/baseline" / app / "gitleaks.json"
        findings = json.loads(source.read_text())
        target = TARGETS / checkout
        head = subprocess.check_output(["git", "-C", str(target), "rev-parse", "HEAD"], text=True).strip()
        if head != PINS[app]:
            raise ValueError(f"{app} checkout differs from the reviewed source pin")
        for index, item in enumerate(findings, 1):
            category, disposition, rationale = classify(app, item)
            path = item["File"]
            at_head = subprocess.run(
                ["git", "-C", str(target), "cat-file", "-e", f"HEAD:{path}"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            ).returncode == 0
            rows.append({
                "id": f"GL-{'JS' if app == 'juice-shop' else 'CR'}-{index:03d}",
                "application": app,
                "history_report_row": index,
                "rule": item["RuleID"],
                "file": path,
                "line": item["StartLine"],
                "commit_prefix": item["Commit"][:12],
                "path_at_pinned_head": str(at_head).lower(),
                "classification": category,
                "disposition": disposition,
                "rationale": rationale,
            })
    with OUTPUT.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} redacted classifications to {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
