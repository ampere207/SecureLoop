# Day 3 — Finding triage

## Inputs

Read the baseline reports from the ignored `reports/raw/baseline/<target>/` directories and the published summary in `reports/baseline/summary.json`. Keep the original JSON files local. The two source pins are in `lab/targets.yml`. The exercise reports in `reports/raw/fixtures/` are excluded.

A finding enters the review queue only when its report completed and identifies an affected component, location, or endpoint. A missing report means coverage is unknown. A scanner result alone is a candidate, not a validated vulnerability.

## Review sequence

1. Record the scanner, rule or advisory ID, target, evidence path, and exact location.
2. Verify the report completed. Note errors, skipped files, and authentication or endpoint coverage.
3. Reproduce or corroborate the behavior within the local lab, or mark the candidate unverified.
4. Deduplicate by target, weakness, affected component, and root cause. Keep all detection sources in the finding notes.
5. Assign a stable `SL-###` ID. Describe the root cause, impact, and affected functionality.
6. Record CWE or OWASP mapping when the evidence supports it.
7. Set severity with a written reason. For a dependency CVE, retain the advisory score and examine exposure, usage, and fix availability.
8. Set a status, owner if relevant, proposed fix, and verification plan.

## Statuses

| Status | Meaning |
| --- | --- |
| New | Imported and awaiting review |
| Validated | Evidence confirms the issue within scope |
| False positive | Evidence contradicts the scanner claim |
| Accepted risk | Confirmed issue with documented reason and review date |
| Remediation planned | Fix selected and tracked |
| Fix implemented | Source change committed and bounded checks run; patched runtime or full regression verification still pending |
| Fixed | Fix and regression checks passed |
| Incomplete evidence | Scan failed, lacked coverage, or needs additional proof |

Do not use `Fixed` based on a single clean rescan. Confirm the application behavior and relevant regression tests.

## Output

Use `reports/findings.csv` as the central register. Give each substantive finding an `assessments/<target>/findings/SL-###.md` case note. Store sensitive request and response evidence locally under ignored report paths. Write a coverage comparison in `reports/coverage-analysis.md` after source and runtime reports exist.

For source findings, include file, line, severity, impact, and suggested fix. For runtime findings, include endpoint, parameter when applicable, weakness class, severity, evidence, and remediation.

## Current state

Day 3 triage of the selected shortlist is complete. The application baseline reports remain under ignored `reports/raw/baseline/`. The register has 15 cases: 14 validated observations with stated proof limits and one false-positive ZAP SQL injection alert, SL-003. All 242 Gitleaks history entries have a disposition in `reports/day-3-gitleaks-triage.csv`; one historical external token needs owner confirmation. Read `reports/day-3-shortlist.md` for priority and coverage limits. Runtime verification and remediation are subsequent work.
