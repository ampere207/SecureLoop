# Application baseline coverage

The pinned local source checkouts and pinned images were assessed. Raw JSON and execution logs are under the ignored `reports/raw/baseline/` directory. The machine-readable status is in `reports/baseline/summary.json`.

| Assessment | Juice Shop | crAPI |
| --- | --- | --- |
| Semgrep OWASP Top Ten rules over application source | 14 candidates, 450 files, 0 errors | 50 candidates, 372 files, 0 errors |
| Gitleaks across Git history, redacted | 217 candidates | 25 candidates |
| Trivy source dependencies | No resolved lockfile; 592 component entries inventoried from the pinned image | 395 candidate occurrences across five manifests |
| Trivy pinned images | 1 of 1 scanned, 179 candidate occurrences | 10 of 10 scanned, 18,189 candidate occurrences |
| ZAP expanded passive scan | Spider found 64 URLs, 3 alert categories | OpenAPI import added 44 URLs, 8 alert categories |
| ZAP active scan | Completed at 100%, 4 alert categories across 19 instances | Completed at 100%, 11 alert categories across 30 instances |

All totals are scanner occurrences. They are neither deduplicated nor validated vulnerabilities. A single package can appear in multiple crAPI images. Gitleaks history contains seeded educational material. ZAP alert categories can have multiple instances.

The Juice Shop source revision has package declarations and no active npm lockfile, so source SCA cannot identify resolved versions. Its pinned runtime image has a vulnerability report and a CycloneDX inventory with 592 component entries. crAPI source and image findings can be compared during triage.

ZAP's expanded plans used one unauthenticated request plus a bounded spider or the pinned local OpenAPI definition. The later active runs reached 100% and saved JSON reports. Both excluded browser-dependent DOM XSS rule 40026 after earlier attempts stalled on browser launch. They did not establish authenticated workflow, business logic, or complete API coverage. The crAPI OpenAPI file may describe routes that require authentication. A completed import means ZAP added routes, not that every route returned a useful response. The high-risk SQL injection alert in the crAPI active report was closed as a source-path false positive in SL-003; the crAPI runtime image revision remains unverified.

The first broad Semgrep scans covered challenge snippets and deployment files and had parser errors. The narrowed application code runs are the baseline and had zero scanner errors. The excluded nonapplication files remain outside this SAST scope.

## Day 3 intake

Day 3 triage of the selected cases is complete. The reviewed shortlist and priority order are in [day-3-shortlist.md](day-3-shortlist.md). The finding register has 14 validated observations with stated proof limits and one false-positive SQL injection alert (SL-003). It distinguishes source or package validation from unverified runtime impact. The crAPI runtime image revision is still unverified; authenticated workflow and business-logic coverage remain outside this baseline.

## Scanner comparison for the selected cases

| Visibility | Day 3 examples | Limit |
| --- | --- | --- |
| Multiple evidence sources | SL-008 through SL-010 and SL-012 combine Semgrep candidates with source review; SL-014 combines Semgrep with image configuration inspection; SL-005 through SL-007 compare Trivy results with source or image versions | Independent corroboration of a location or version does not prove runtime impact |
| Source review beyond scanner alerts | SL-001, SL-002, SL-004, SL-011, SL-013 and SL-015 were selected through manual source review | Automated results alone did not establish these trust-boundary or configuration details |
| Scanner-specific candidate | ZAP raised SL-003, which source-path review closed as a false positive | Stateful OTP responses and missing response-pair evidence limit the scanner claim |
| Secrets history | [Gitleaks triage](day-3-gitleaks.md) classifies all 242 history entries; two compiled-key hits link to SL-008 | One historical external integration token needs owner confirmation; no Gitleaks-only case was promoted into the application finding register |

The passive and active ZAP baselines were unauthenticated. They cannot validate SL-011's cross-session boundary or establish whether dependency advisory paths are reachable. These are coverage limits, not negative test results. The source review and image inventory also cannot prove that every affected path is exposed in the running application.
