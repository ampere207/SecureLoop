# Day 10 — portfolio review

The [README](../README.md) now opens with a concise project outcome and links to [portfolio wording](../docs/portfolio.md). The portfolio page gives evidence-backed metrics and resume bullets. The Day 4 record is explicitly labeled as a historical snapshot, with later verification linked from it.

## Claim audit

| Published claim | Check |
| --- | --- |
| Two local application targets | `lab/targets.yml` and `docs/scope.md` identify Juice Shop and crAPI |
| Four scanner types | Semgrep, Gitleaks, Trivy, and ZAP are recorded in `reports/coverage-analysis.md` |
| Fifteen reviewed cases: 14 validated observations, one false positive | 15 rows in `reports/findings.csv`; SL-003 is the false positive |
| Four remediations across two forks | SL-001, SL-002, SL-010, and SL-011 in `reports/findings.csv` and `remediation/day-5.md` |
| Three Semgrep rules, four baseline matches, zero fixed-file matches | `reports/day-6-detection-rules.md` |
| Four chatbot tests | `remediation/day-5.md` |
| Hosted assessment pass and gate behavior | `reports/day-9-assessment-ci.md` links the successful assessment, passing demonstration, and intentionally blocked demonstration |

All published scanner totals are described as candidates or occurrences. Security findings and fixes are counted from the reviewed register. The portfolio wording does not claim full application coverage or a completed fix for findings still marked `Validated`.

## Final checks

On 2027-01-02, `python3 -m unittest discover -s tests -q` passed all eight tests, `git diff --check` passed, and all local relative links across the repository's 46 Markdown files resolved. The Day 9 hosted workflows had already completed; the new content is documentation.
