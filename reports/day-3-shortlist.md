# Application finding shortlist

Day 3 triage is complete for the 15 selected cases in the [finding register](findings.csv): 14 validated source, package, image-configuration, or local-runtime observations and one false-positive ZAP SQL injection alert (SL-003). **Validated does not mean that every described exploit or impact was reproduced.** Each case note states the proof boundary and follow-up check. The two training targets are intentionally vulnerable; these notes support triage and remediation exercises, not a claim that every scanner alert is an exploitable application flaw.

## Recommended order

| Priority | Cases | Why review them first |
| --- | --- | --- |
| 1 | SL-011, SL-001, SL-002, SL-009 | Clear data or code trust boundaries; useful for authorization, SQL parameterization, and regression-test practice |
| 2 | SL-010, SL-008, SL-007 | Source-backed redirect and token-handling risks; SL-010 also has local HTTP confirmation |
| 3 | SL-005, SL-006 | Confirmed affected chatbot dependency versions; trace vulnerable feature reachability and upgrade compatibility |
| 4 | SL-004, SL-012, SL-015, SL-013, SL-014 | Logging, transport, and runtime-hardening fixes; some depend on DEBUG, HTTPS, or process privileges |
| Closed as false positive | SL-003 | The pinned OTP source path compares `otp` in Java and does not use it in a SQL query; ZAP saved no response pair or SQL evidence |

## Coverage and limits

- The Juice Shop redirect was checked against the local running service. Its allowlist accepted a destination whose origin was not on the list because an allowed URL appeared in a query value. No redirect was followed.
- Both local applications were stopped at the start of this review. Juice Shop was started for the bounded redirect check. crAPI runtime behavior was not tested in this pass.
- The six pinned crAPI application images were inspected. Each has an empty `Config.User`; running worker UIDs still require verification.
- Trivy establishes affected installed versions for SL-005 through SL-007. It does not establish that the advisory's vulnerable function is reachable from an application request.
- Sensitive values from source and reports are omitted from the published notes. Raw scanner output remains under ignored `reports/raw/baseline/`.
- SL-003's verdict is source-path triage. The crAPI image revision is unverified, and the service was unavailable for a runtime check in this review.
