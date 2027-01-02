# SecureLoop

**An end-to-end application security assessment, remediation, and continuous verification lab.**

SecureLoop applies a product security workflow to two intentionally vulnerable applications: [OWASP Juice Shop](https://github.com/juice-shop/juice-shop), a web application, and [OWASP crAPI](https://github.com/OWASP/crAPI), a microservice and API application. It connects source review and security testing to finding triage, code-level fixes, regression evidence, custom detection rules, and CI/CD security checks.

| Measured outcome | Result |
| --- | --- |
| Applications assessed | **2** — Juice Shop and crAPI |
| Assessment tools | **4** — Semgrep, OWASP ZAP, Trivy, and Gitleaks |
| Selected cases reviewed | **15** — 14 validated observations and 1 false-positive alert |
| Findings remediated | **4** across the two application forks |
| Custom detection rules | **3** Semgrep rules, each with positive and negative tests |
| CI/CD workflows | Fast checks on pull requests and pushes; manual application assessment with a reviewed baseline gate |

## The security pipeline

```text
Pinned application source + local Docker environments
                         ↓
SAST · DAST · dependency and image scanning · secrets detection
                         ↓
Evidence review → triage → severity and root-cause analysis
                         ↓
Source remediation → regression tests → before/after verification
                         ↓
Custom detection → normalized reporting → GitHub Actions gates
```

### 1. Assess and triage

The assessment combines **Semgrep** source analysis, **Gitleaks** repository and history checks, **Trivy** dependency and container image inventories, and **OWASP ZAP** runtime testing. Source review connects scanner candidates to the affected code paths. The [finding register](reports/findings.csv) records classification, severity rationale, root cause, impact, status, and verification evidence; [case notes](assessments/) retain the reviewed details. One high-rated ZAP SQL injection alert was closed as a [false positive](assessments/crapi/findings/SL-003.md) after tracing the OTP code path.

The [assessment coverage](reports/coverage-analysis.md) and [baseline summary](reports/baseline/summary.json) provide the underlying scan record. Scanner candidate totals are kept separate from validated findings.

### 2. Remediate and verify

Changes were implemented in the [Juice Shop fork](https://github.com/ampere207/juice-shop) and [crAPI fork](https://github.com/ampere207/crAPI), with the assessment and evidence kept in this repository.

| Finding | Security change | Verification |
| --- | --- | --- |
| [SL-001](remediation/SL-001.md) · login SQL injection | Parameterized the authentication query | Rebuilt Juice Shop image: valid login succeeded; SQL-shaped email was rejected; 2FA transition preserved |
| [SL-002](remediation/SL-002.md) · product search SQL injection | Bound the search term and treated `LIKE` wildcards literally | Rebuilt image: ordinary search worked; SQL-shaped input remained data |
| [SL-010](remediation/SL-010.md) · open redirect | Validated parsed destination origin and path | Baseline redirected to an untrusted host; patched route rejected it while allowing the approved destination |
| [SL-011](remediation/SL-011.md) · cross-session retrieval | Required a session ID and filtered Chroma retrieval by session metadata | Four chatbot tests passed, including a real in-memory Chroma two-session isolation check |

The [verification record](remediation/day-5.md) links the focused tests and before/after evidence. Each fix is tied to a reviewed finding and a checked behavior.

### 3. Detect and prevent regression

Three [custom Semgrep rules](config/semgrep/secureloop/) encode patterns encountered in the remediations: interpolated Sequelize SQL, substring-based redirect allowlisting, and a Chroma retriever without a session filter. Their positive and negative fixtures passed **3/3** rule tests. The rules found **four expected locations** in pinned baseline files and **zero** in the corresponding fixed files ([rule results](reports/day-6-detection-rules.md)).

The Python [`secureloop` reporting utility](secureloop/) normalizes Semgrep, Gitleaks, Trivy, and ZAP output and compares findings within matching scan scopes ([reporting guide](reports/day-7-reporting.md)).

**CI/CD integration:** [Fast GitHub Actions checks](.github/workflows/fast-security.yml) run on pull requests and pushes to `main`, testing the reporting code, comparison behavior, and custom Semgrep rules. A separate [manual assessment workflow](.github/workflows/manual-assessment.yml) checks the pinned application forks with Semgrep, Gitleaks, Trivy, and bounded ZAP requests against runner-local targets. It publishes a sanitized summary and fails when required scan evidence is unusable or a new custom-rule candidate breaks the reviewed baseline. Together, these workflows put repeatable security checks and a regression gate into the development process.

The [hosted assessment passed](https://github.com/ampere207/SecureLoop/actions/runs/53239848519). Separate runs demonstrated a [passing baseline](https://github.com/ampere207/SecureLoop/actions/runs/53239741817) and a [blocked synthetic new candidate](https://github.com/ampere207/SecureLoop/actions/runs/53239820220). The [CI evidence](reports/day-9-assessment-ci.md) records the exact workflow scope and results.

## Reproduce the lab

The targets run in separate Docker Compose projects on loopback. Source revisions and runtime images are pinned in [target definitions](lab/targets.yml) and the Compose files. Use synthetic accounts and data. The [setup guide](docs/setup.md) covers the local checkouts and scanner prerequisites.

```bash
make check-sources
make check-tools
make setup
make juice-shop     # http://127.0.0.1:3000
make shutdown
make crapi          # http://127.0.0.1:8888
make shutdown
```

For implementation detail, see the [architecture](docs/architecture.md), [scope](docs/scope.md), [evidence guide](reports/README.md), and [verified project outcomes](docs/portfolio.md). Original scanner output stays local; the repository publishes reviewed findings, reproducible rules, code changes, and verification records.
