# SecureLoop

**Application security, from first finding to lasting fix.**

**Portfolio snapshot:** Assessed two intentionally vulnerable applications with Semgrep, Gitleaks, Trivy, and ZAP; reviewed 15 selected cases (14 validated observations and one false-positive alert); remediated four findings across two source forks; built three custom Semgrep rules; and deployed fast and manual GitHub Actions security workflows. [See the verified project outcomes](docs/portfolio.md).

SecureLoop is a local security engineering lab built around two intentionally vulnerable applications, [OWASP Juice Shop](https://github.com/juice-shop/juice-shop) and [OWASP crAPI](https://github.com/OWASP/crAPI). The goal is to follow a finding through its full lifecycle: collect evidence, decide whether it matters, fix the cause in source code, verify the behavior, and add a check that helps prevent its return.

```text
Pinned source and images
          ↓
SAST · secrets · dependencies · containers · DAST
          ↓
Validate → prioritize → remediate → regression test
          ↓
Baseline comparison → CI security gates
```

## The lab

| Target | Role | Local entry point |
| --- | --- | --- |
| **Juice Shop** | Primary web application for source review, remediation, and regression tests | `http://127.0.0.1:3000` |
| **crAPI** | API and microservice target for focused authorization and service security work | `http://127.0.0.1:8888` |

Both applications run in separate Docker Compose projects on the local Docker Desktop engine. Their upstream source revisions and runtime image digests are pinned in [target definitions](lab/targets.yml) and Compose files. Application changes belong in the [Juice Shop fork](https://github.com/ampere207/juice-shop) and [crAPI fork](https://github.com/ampere207/crAPI), with this repository holding the assessment method, shared tooling, findings, and evidence links.

## Security workflow

| Stage | What it produces |
| --- | --- |
| **Assess** | Semgrep source findings, Gitleaks history findings, Trivy dependency and image reports, and ZAP runtime observations |
| **Validate and prioritize** | Reviewed findings with evidence, affected component, severity rationale, root cause, and a clear status |
| **Remediate** | Focused changes in the application forks, linked to the finding they address |
| **Verify** | Security regression tests, functional checks, and before-and-after evidence |
| **Prevent** | Custom Semgrep rules, report comparison, and security checks in GitHub Actions |

The desired outcome is a small, reproducible set of **verified security improvements**. Scanner alerts are candidates for review. Counts of alerts are not counts of confirmed vulnerabilities.

## Current assessment evidence

Baseline reports have been collected for both applications. The application code Semgrep runs completed with zero scanner errors. Git history, dependency or runtime image, and expanded passive ZAP reports are also available. The [coverage analysis](reports/coverage-analysis.md) states what each run reached and where coverage is limited. The [baseline summary](reports/baseline/summary.json) provides machine-readable counts and status.

The raw reports stay local under `reports/raw/baseline/` and are excluded from Git. Day 3 triage of the selected cases is recorded in [the finding register](reports/findings.csv) and individual case notes under `assessments/`: 14 validated observations with explicit proof limits and one false-positive SQL injection alert. Both ZAP active runs completed and saved reports. They were unauthenticated and excluded the browser-dependent DOM XSS rule.

Day 4 source remediations for SL-001, SL-002, SL-010 and SL-011 are committed in the two application forks. [The remediation record](remediation/day-4.md) links each change. [Day 5 verification](remediation/day-5.md) records patched Juice Shop HTTP checks, a pinned baseline comparison, and a real in-memory Chroma session isolation test. The finding register distinguishes verified fix boundaries from remaining full-build and end-to-end coverage gaps.

[Day 6 detection rules](reports/day-6-detection-rules.md) cover the three source patterns behind those fixes. All three rule fixture tests passed; the rules found the four expected baseline locations and no matches in the corresponding fixed files.

[Day 7 reporting](reports/day-7-reporting.md) adds a Python utility that normalizes Semgrep, Gitleaks, Trivy, and ZAP candidates, compares like-for-like runs, and labels missing coverage. Run `make report` to generate the local comparison from the saved lab evidence.

[Day 8 fast CI](reports/day-8-fast-ci.md) checks the reporting utility, a synthetic comparison, and custom Semgrep rule fixtures on pull requests and pushes to `main`.

[Day 9 manual assessment CI](reports/day-9-assessment-ci.md) runs scoped scanners against the two pinned lab forks, checks bounded loopback responses through ZAP, and applies a reviewed baseline gate to the fixed source patterns. Its [hosted assessment](https://github.com/ampere207/SecureLoop/actions/runs/53239848519) and [passing gate demonstration](https://github.com/ampere207/SecureLoop/actions/runs/53239741817) succeeded; a [synthetic new candidate was blocked](https://github.com/ampere207/SecureLoop/actions/runs/53239820220). Only a sanitized summary is retained as a workflow artifact.

[Day 10 portfolio review](reports/day-10-portfolio.md) audits the published claims and provides evidence-backed resume wording.

## Run the local environment

The workstation uses Kali in WSL2 with native Semgrep, Gitleaks, Trivy, and ZAP. Docker Desktop runs the applications. See [setup](docs/setup.md) for the source checkouts and tool installation.

```bash
make check-sources  # verify both pinned source checkouts
make check-tools    # exercise the four native scanners on safe fixtures
make setup          # validate Docker and Compose configuration
make juice-shop     # start Juice Shop on localhost:3000
make shutdown       # stop lab containers, keeping database volumes
make crapi          # start crAPI on localhost:8888
make shutdown
```

Run one application at a time on a memory-constrained workstation. Use synthetic accounts and keep the lab on localhost.

## Explore the repository

| Path | Purpose |
| --- | --- |
| [`lab/`](lab/) | Pinned targets and Compose configuration |
| [`config/`](config/) | Scanner rules and configuration |
| [`reports/`](reports/) | Baseline metadata, coverage analysis, and reviewed summaries |
| [`assessments/`](assessments/) | Application assessments and finding case notes |
| [`remediation/`](remediation/) | Before-and-after remediation records |
| [`scripts/`](scripts/) | Reusable checks and report processing |
| [`policies/`](policies/) | Baseline-aware security gate policy |
| [`.github/workflows/`](.github/workflows/) | Continuous security workflows |

For the assessment boundaries and runtime design, read [scope](docs/scope.md) and [architecture](docs/architecture.md). The [evidence guide](reports/README.md) explains how raw scanner output and reviewed material are handled.
