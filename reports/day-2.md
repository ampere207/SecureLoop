# Day 2 · Scanner exercises

Application assessment results are recorded in `reports/coverage-analysis.md` and `reports/baseline/summary.json`. The exercise results below are separate from those baselines.

The [preflight snapshot](baseline/metadata.json) records the environment. These exercises use synthetic inputs. They contribute no application findings or remediation metrics.

| Tool | Evidence under ignored reports/raw/fixtures/ | Verified result |
| --- | --- | --- |
| Semgrep | print.json | Direct print calls on lines 2 and 3, no reported errors |
| Gitleaks | gitleaks.json | One deliberate secureloop-demo marker |
| Trivy | trivy-sbom.json | CycloneDX inventory includes lodash 4.17.21 |
| ZAP | zap.json | One loopback HTML response, HTTP 200, two medium and two low passive alerts |

## Handoff to triage

The application baselines are recorded in `reports/baseline/summary.json`, with scope and limits in `reports/coverage-analysis.md`. Before triage, distinguish scanner candidates from validated findings. Record each run following the [evidence guide](README.md). A component inventory alone cannot establish vulnerability status.

Both application active ZAP runs completed at 100% and saved JSON reports under `reports/raw/baseline/<target>/zap-active-api.json`. They used unauthenticated coverage and excluded rule 40026 because its browser dependency failed in this WSL environment. The reports are inputs to finding validation, not confirmed vulnerability lists.

## ZAP exercise

Run `make zap-demo` from the project root. The script starts a temporary Python HTTP server on loopback, requests one static page through ZAP, waits for passive processing, checks that the site appears in the report and replaces the local exercise JSON. It stops the server on exit.

The sample page lacked CSP, framing protections and a content type options header. Its server also disclosed version information. The first two were rated medium and the latter two low. The parenthesized label is confidence. The exercise covers one response and excludes active testing, authentication and application workflows.
