# Day 9 — manual assessment and reviewed baseline gate

The [manual assessment workflow](../.github/workflows/manual-assessment.yml) has three dispatch modes: `assessment`, `gate-pass`, and `gate-block`. It runs only on request. The assessment mode checks out the operator's published fixed forks at Juice Shop `8dfeaf9f921a5c72a56669a77cadfa534c8b68c6` and crAPI `12bb338f43de43257d51d3186dbefa5e49c22826`, verifies both commits, and scans only those local training targets. GitHub-hosted runners cannot reach this workstation's loopback services, so bounded runtime requests start the pinned Compose targets inside the runner. No third-party application is assessed.

## Scan coverage and evidence

| Scanner | Scope | Use of output |
| --- | --- | --- |
| Semgrep 1.190.0 | Day 6 custom rules on the four remediated source files | Required by the blocking gate |
| Gitleaks 8.26.0 | Directory scan of each fixed fork; Git history is excluded | Redacted candidate counts and coverage, for review |
| Trivy 0.76.2 | Vulnerability inventory from each fixed fork filesystem | Counts when resolved manifests exist; `limited` when no Results are returned |
| ZAP | One explicit GET request to each pinned application's loopback root, then passive processing | Bounded HTTP coverage only; no spider, active scan, authentication, or API coverage claimed |

Only `summary.md` is uploaded as an artifact and written to the GitHub job summary. Scanner JSON, Gitleaks candidate fields, and ZAP request evidence stay on the temporary runner. The target source commits and container image digests are fixed in the workflow and Compose files. Scanner containers and GitHub actions use immutable digest or commit references.

## Gate policy

[`day9-policy.json`](../config/ci/day9-policy.json) is a reviewed, safe baseline for the four fixed source files: all Day 6 custom-rule keys are absent. [`secureloop.gate`](../secureloop/gate.py) requires both scoped Semgrep runs to complete, checks that all four expected files were scanned, and blocks any new candidate key. [`scripts.day9_evidence`](../scripts/day9_evidence.py) also blocks missing, failed, or unusable Gitleaks, Trivy, and ZAP reports. Trivy's `limited` status is recorded when a filesystem has no vulnerability Results; it is not counted as a clear assessment. Scanner candidates still require human triage before being called vulnerabilities.

The synthetic gate fixtures in `tests/fixtures/day9/` demonstrate a passing reviewed baseline, a blocked new SQL candidate, and a blocked partial scan. Locally:

```bash
python3 -m unittest discover -s tests -v
python3 -m secureloop.gate --policy config/ci/day9-policy.json --manifest tests/fixtures/day9/pass-manifest.json
python3 -m secureloop.gate --policy config/ci/day9-policy.json --manifest tests/fixtures/day9/block-manifest.json
```

The last command is expected to exit 1. The real fixed-source Semgrep scans also passed the gate locally with all four expected files scanned and zero custom-rule matches. The full hosted workflow results and exact coverage status will be linked here after execution.
