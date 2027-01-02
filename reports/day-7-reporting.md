# Day 7 — reporting utility

The standard-library Python `secureloop` utility reads local Semgrep, Gitleaks, Trivy, and ZAP JSON. It produces a normalized, scoped comparison and a Markdown report. It never copies Gitleaks `Secret` or `Match`, Trivy descriptions, or ZAP attack and evidence fields into the report. ZAP URLs are reduced to paths without hosts or query values. Original scanner reports remain under ignored `reports/raw/`.

## Run it

From the repository root, with the saved local reports present:

```bash
make report
python3 -m unittest discover -s tests -v
```

The generated file is `reports/raw/day7/comparison.md`. The equivalent explicit command is:

```bash
python3 -m secureloop report \
  --baseline config/reporting/day7-baseline.json \
  --current config/reporting/day7-current.json \
  --register reports/findings.csv \
  --links config/reporting/review-links.csv \
  --output reports/raw/day7/comparison.md
```

For a new run, copy a manifest and replace each report path, status, version, scope, and config with the actual run details. Paths are relative to the manifest file. Each report entry needs `target`, `scanner`, `scope`, `config`, `status`, and `path`; `version` and `note` are optional. Allowed scanner names are `semgrep`, `gitleaks`, `trivy`, and `zap`. Status `complete` means the stated scoped run completed and has a usable report. Use `limited` or `failed` for runs unsuitable for asserting that an old alert disappeared. A bounded unauthenticated ZAP run can be complete **within its stated scope** while still having limited application coverage.

The comparison only joins runs with the same target, scanner, scope, and config. It labels candidates `New`, `Still reported`, or `No longer reported` only when both comparable runs are complete and parseable. A missing run, missing JSON, Semgrep error, zero-file Semgrep scan, empty Trivy results, or empty ZAP site list becomes a coverage gap. A `No longer reported` label is a scanner observation, not proof of a fix. Review the source and Day 5 runtime evidence before making that claim.

Stable candidate keys use scanner rule or advisory and location within the explicit scope. Semgrep uses its fingerprint where available; Gitleaks uses its fingerprint internally, never its secret value. ZAP drops URL hosts and query strings. The optional `review-links.csv` maps exact candidate rule and location pairs to finding IDs in `reports/findings.csv`. These links are human-reviewed. The register's status counts appear separately; scanner candidate counts are never called validated vulnerability counts.

## Real lab run

The sample baseline manifest covers both applications and reads eight saved Day 2 reports plus two Day 6 custom-rule baseline reports. The current manifest contains only the two comparable Day 6 custom-rule scans of fixed source. The utility parsed all four scanner formats, reported the four custom-rule alerts as **no longer reported**, linked them to SL-001, SL-002, SL-010, and SL-011, and listed **eight missing current comparisons** for the other scanner scopes. It did not infer that those missing scans were clear. The complete generated report stays local at `reports/raw/day7/comparison.md`.

The four tests use synthetic reports to check all parsers, secret and URL redaction, the three change labels, explicit review links, and missing or zero-target scan behavior. This utility reports observed candidates; it does not triage new alerts or replace scanner-specific coverage review.
