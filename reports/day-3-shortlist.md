# Application finding shortlist

Day 3 triage covered the 15 selected cases in the [finding register](findings.csv): 14 validated source, package, image-configuration, or local-runtime observations and one false-positive ZAP SQL injection alert (SL-003). Four of the validated cases now have [Day 4 source fixes](../remediation/day-4.md) and are marked `Fix implemented` pending patched-runtime verification. **Validated does not mean that every described exploit or impact was reproduced.** Each case note states the proof boundary and follow-up check. The two training targets are intentionally vulnerable; these notes support triage and remediation exercises, not a claim that every scanner alert is an exploitable application flaw.

The separate [Gitleaks history triage](day-3-gitleaks.md) classifies every history candidate without counting repeated commits or training fixtures as new application vulnerabilities. One historical external integration token still needs owner confirmation of validity or revocation.

## Recommended order

| Priority | Cases | Why review them first |
| --- | --- | --- |
| 1 | SL-011, SL-001, SL-002, SL-009 | Clear data or code trust boundaries; useful for authorization, SQL parameterization, and regression-test practice |
| 2 | SL-010, SL-008, SL-007 | Source-backed redirect and token-handling risks; SL-010 also has local HTTP confirmation |
| 3 | SL-005, SL-006 | Confirmed affected chatbot dependency versions; trace vulnerable feature reachability and upgrade compatibility |
| 4 | SL-004, SL-012, SL-015, SL-013, SL-014 | Logging, transport, and runtime-hardening fixes; some depend on DEBUG, HTTPS, or process privileges |
| Closed as false positive | SL-003 | The pinned OTP source path compares `otp` in Java and does not use it in a SQL query; ZAP saved no response pair or SQL evidence |

## OWASP context

The case notes and register use specific CWE or CVE identifiers. For broader interview and reporting context, the selected cases align with these OWASP Top 10:2021 categories where applicable:

| Category | Cases | Basis |
| --- | --- | --- |
| A01 Broken Access Control | SL-011 | Missing session boundary in retrieval |
| A02 Cryptographic Failures | SL-008, SL-013 | Embedded signing key or disabled certificate verification |
| A03 Injection | SL-001, SL-002, SL-009 | SQL query interpolation or server-side code evaluation |
| A05 Security Misconfiguration | SL-010, SL-014 | Redirect allowlist or container runtime privilege configuration |
| A06 Vulnerable and Outdated Components | SL-005, SL-006, SL-007 | Affected dependency versions; application reachability remains unverified |
| A09 Security Logging and Monitoring Failures | SL-004, SL-012, SL-015 | Sensitive data included in logs |

SL-003 is excluded because its specific SQL injection claim was closed as a false positive. These broad mappings do not increase the validation level of any case.

## Coverage and limits

- The Juice Shop redirect was checked against the local running service. Its allowlist accepted a destination whose origin was not on the list because an allowed URL appeared in a query value. No redirect was followed.
- Both local applications were stopped at the start of this review. Juice Shop was started for the bounded redirect check. crAPI runtime behavior was not tested in this pass.
- The six pinned crAPI application images were inspected. Each has an empty `Config.User`; running worker UIDs still require verification.
- Trivy establishes affected installed versions for SL-005 through SL-007. It does not establish that the advisory's vulnerable function is reachable from an application request.
- Sensitive values from source and reports are omitted from the published notes. Raw scanner output remains under ignored `reports/raw/baseline/`.
- SL-003's verdict is source-path triage. The crAPI image revision is unverified, and the service was unavailable for a runtime check in this review.
