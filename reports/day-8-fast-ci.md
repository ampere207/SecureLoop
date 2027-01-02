# Day 8 — fast pull request checks

[`fast-security.yml`](../.github/workflows/fast-security.yml) runs on pull requests, pushes to `main`, and manual dispatch. It runs four standard-library Python reporting tests, the synthetic report comparison smoke check, and the three custom Semgrep rule fixture tests. The job uses a read-only repository token, does not retain checkout credentials, has no secrets, and has a 12-minute limit. The checkout and Python setup actions are pinned to the commits for [checkout v6.0.2](https://github.com/actions/checkout/releases/tag/v6.0.2) and [setup-python v6.1.0](https://github.com/actions/setup-python/releases/tag/v6.1.0). Semgrep is pinned to 1.190.0.

The synthetic reports in `tests/fixtures/ci/` include one new candidate, one still reported candidate, and one no longer reported candidate. `scripts/check_ci_report.py` runs the comparison and requires those three results with no coverage gaps. A separate fixture has a zero-file current scan; the smoke check exits nonzero for it. These fixtures are CI tests, not application findings.

## Local verification

```bash
python3 -m unittest discover -s tests -v
python3 -m scripts.check_ci_report --output reports/raw/day8/ci-report.md
SEMGREP_SEND_METRICS=off semgrep test config/semgrep/secureloop
```

All commands passed locally: 4/4 Python tests, the reporting smoke check, and 3/3 Semgrep rule tests. The workflow YAML parsed with all three triggers. To demonstrate a blocked report check without changing the repository:

```bash
python3 -m scripts.check_ci_report \
  --current tests/fixtures/ci/current-incomplete.json \
  --output reports/raw/day8/ci-report-incomplete.md
```

That command exited 1 with `coverage_gaps=1`. Generated reports stay under ignored `reports/raw/day8/`. The first [GitHub-hosted push run](https://github.com/ampere207/SecureLoop/actions/runs/53237910534) completed successfully on commit `33f67e0d14d32efed23439a5003c4be8c121974b`; all workflow steps passed. The deliberately incomplete fixture was tested locally, not as a hosted failing run. Day 9 adds the heavier, baseline-aware application assessment workflow; this fast check tests SecureLoop's reporting code and custom rule definitions only.
