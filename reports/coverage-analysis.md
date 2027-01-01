# Application baseline coverage

The pinned local source checkouts and pinned images were assessed. Raw JSON and execution logs are under the ignored `reports/raw/baseline/` directory. The machine-readable status is in `reports/baseline/summary.json`.

| Assessment | Juice Shop | crAPI |
| --- | --- | --- |
| Semgrep OWASP Top Ten rules over application source | 14 candidates, 450 files, 0 errors | 50 candidates, 372 files, 0 errors |
| Gitleaks across Git history, redacted | 217 candidates | 25 candidates |
| Trivy source dependencies | No resolved lockfile; 592 component entries inventoried from the pinned image | 395 candidate occurrences across five manifests |
| Trivy pinned images | 1 of 1 scanned, 179 candidate occurrences | 10 of 10 scanned, 18,189 candidate occurrences |
| ZAP expanded passive scan | Spider found 64 URLs, 3 alert categories | OpenAPI import added 44 URLs, 8 alert categories |
| ZAP active scan | Full-context job exceeded 240 seconds; focused API job also stalled without a report | Full-context job exceeded 150 seconds without a report |

All totals are scanner occurrences. They are neither deduplicated nor validated vulnerabilities. A single package can appear in multiple crAPI images. Gitleaks history contains seeded educational material. ZAP alert categories can have multiple instances.

The Juice Shop source revision has package declarations and no active npm lockfile, so source SCA cannot identify resolved versions. Its pinned runtime image has a vulnerability report and a CycloneDX inventory with 592 component entries. crAPI source and image findings can be compared during triage.

ZAP's expanded plans used one unauthenticated request plus a bounded spider or the pinned local OpenAPI definition. They did not establish authenticated workflow, business logic, or complete API coverage. The crAPI OpenAPI file may describe routes that require authentication. A completed import means ZAP added routes, not that every route returned a useful response. Both active scan attempts started, exceeded the outer process timeout, and produced no usable report. Treat active DAST as unassessed.

The first broad Semgrep scans covered challenge snippets and deployment files and had parser errors. The narrowed application code runs are the baseline and had zero scanner errors. The excluded nonapplication files remain outside this SAST scope.

## Day 3 intake

Review a small set of source, dependency, image, and runtime candidates. Verify behavior and affected versions before assigning stable finding IDs. Keep false positives, duplicate sources, and coverage gaps visible. The empty `reports/findings.csv` remains the starting register.
