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

The last command is expected to exit 1. The real fixed-source Semgrep scans also passed the gate locally with all four expected files scanned and zero custom-rule matches.

## Hosted verification

All three dispatch modes ran against commit `638c9cbe07ba3073dd1c480a9c4bb2a45169ec0a`:

| Mode | Result | Evidence |
| --- | --- | --- |
| `assessment` | Success; both targets started, scanners ran, summary uploaded, gate passed | [Hosted assessment run](https://github.com/ampere207/SecureLoop/actions/runs/53239848519) |
| `gate-pass` | Success with reviewed synthetic baseline | [Passing gate demonstration](https://github.com/ampere207/SecureLoop/actions/runs/53239741817) |
| `gate-block` | Expected failure: new `secureloop.sequelize-interpolated-sql` candidate at `routes/login.ts:34` | [Blocking gate demonstration](https://github.com/ampere207/SecureLoop/actions/runs/53239820220) |

The hosted assessment's uploaded `day9-assessment-summary` artifact reports:

| Target | Semgrep | Gitleaks | Trivy | ZAP |
| --- | ---: | ---: | ---: | ---: |
| Juice Shop | 0, complete | 74, complete | 0, **limited** | 3, complete |
| crAPI | 0, complete | 11, complete | 400, complete | 5, complete |

These are scanner candidate counts, not validated vulnerability counts. Juice Shop's Trivy filesystem scan returned no resolved vulnerability Results, so its zero does **not** mean no vulnerable dependencies. ZAP observed only the application roots under one explicit GET per target and passive processing. The artifact contains the sanitized summary only; raw reports were not published.

### Juice Shop Trivy follow-up

The fixed fork checkout contains `package.json` files but no dependency lockfile, so the Day 9 filesystem scan had no resolved Node dependency inventory. A local retry scanned the exact image digest from `lab/juice-shop/compose.yml` with `trivy image --scanners vuln` and a freshly downloaded vulnerability database (downloaded 2027-01-02 03:21 UTC; database `UpdatedAt` 2026-12-31 07:08 UTC). The ignored raw report is `reports/raw/day9/juice-shop-image-retry-fresh.json`.

| Image inventory | Packages | Trivy candidates |
| --- | ---: | ---: |
| Debian 13.7 OS packages | 14 | 84 |
| Node packages | 577 | 101 |

This resolves the **image inventory** gap for the pinned runtime image; it does not turn the historical hosted filesystem result into a complete scan. The image is the pinned published Juice Shop image, not a build of the remediated source fork. The 185 records are scanner candidates that require triage and can include multiple vulnerabilities per package.

This Day 9 assessment does not fill Day 7's eight missing baseline comparisons: the scopes differ from the earlier Git history, image, broad source, and expanded runtime scans. Those comparisons remain open until matching evidence is collected.
