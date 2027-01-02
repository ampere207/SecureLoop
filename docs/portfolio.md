# SecureLoop — verified project outcomes

SecureLoop is a self-directed AppSec lab built around two local, intentionally vulnerable applications: OWASP Juice Shop and OWASP crAPI. It follows findings from assessment and triage through source fixes, regression checks, custom detection, and GitHub Actions gates.

## Outcomes

| Outcome | Verified result | Evidence |
| --- | --- | --- |
| Assessment and triage | Four scanner types used across two targets; 15 selected cases reviewed, including 14 validated observations and one false-positive SQL injection alert | [Coverage analysis](../reports/coverage-analysis.md), [finding register](../reports/findings.csv), [triage record](../docs/day-3/triage.md) |
| Remediation | Four findings changed across two application forks: two SQL injection paths, one open redirect, and one cross-session chat retrieval path | [Remediation index](../remediation/day-4.md), [verification](../remediation/day-5.md) |
| Regression evidence | Rebuilt Juice Shop image passed focused HTTP checks for login, search, redirects, and the 2FA transition; crAPI passed four chatbot tests, including real in-memory Chroma session isolation | [Day 5 verification](../remediation/day-5.md) |
| Detection engineering | Three custom Semgrep rules; 3/3 positive and negative fixture tests passed; four expected baseline matches and zero matches in corresponding fixed files | [Day 6 results](../reports/day-6-detection-rules.md) |
| Reporting and CI | Python utility normalizes four scanner formats; fast CI and manual assessment workflows deployed; hosted assessment and passing gate succeeded, and a synthetic new candidate was blocked | [Day 7 utility](../reports/day-7-reporting.md), [Day 8 CI](../reports/day-8-fast-ci.md), [Day 9 hosted evidence](../reports/day-9-assessment-ci.md) |

Scanner counts describe candidates, not distinct confirmed vulnerabilities. The reviewed finding register and remediation case studies are the source for security conclusions.

## Resume wording

Select two or three bullets to fit the role and available space:

- Built SecureLoop, a two-target AppSec lab using Semgrep, Gitleaks, Trivy, and ZAP; reviewed 15 selected cases and documented 14 validated observations plus one false-positive alert with evidence and severity rationale.
- Remediated four source findings across OWASP Juice Shop and crAPI forks, including SQL injection, open redirect, and cross-session retrieval paths; verified fixes with rebuilt-image HTTP checks and four chatbot tests.
- Authored three custom Semgrep rules with positive and negative fixtures; confirmed four baseline pattern matches and zero matches in the corresponding fixed files.
- Built a Python report comparison tool for four scanner formats and deployed GitHub Actions checks with a reviewed baseline gate; demonstrated both a passing hosted assessment and a blocked synthetic new candidate.

The project presents focused, evidenced engineering work. Use the exact finding and test wording above when discussing results in interviews; the linked case studies contain the implementation details and verification steps.
