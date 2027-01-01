# Day 3 Gitleaks history triage

Gitleaks 8.26.0-1+b1 scanned the pinned Git histories. The saved, redacted baseline reports contain 217 Juice Shop and 25 crAPI candidates. [The row-level disposition register](day-3-gitleaks-triage.csv) classifies **all 242 history report entries** by rule, source path, and commit. It contains no matched values, tokens, or key material. Row IDs point to the corresponding one-based entry in the ignored `reports/raw/baseline/<target>/gitleaks.json` file. The register is candidate-level: repeated commits and files can represent the same underlying material.

| Disposition | Juice Shop | crAPI | Reason |
| --- | ---: | ---: | --- |
| Reviewed training material | 210 | 25 | Synthetic test credentials and JWTs, seeded challenge values, bundled Postman tokens, and public demo TLS keys |
| False positive | 4 | 0 | Three passkey provider labels and one public token contract address are not credentials |
| Linked to SL-008 | 2 | 0 | Historical compiled copies of the source-embedded Juice Shop signing key |
| Needs owner confirmation | 1 | 0 | Historical Code Climate `repo_token` value; no longer in the pinned source, but validity or revocation cannot be proved locally |
| **Total history entries** | **217** | **25** | |

The Juice Shop Terraform private-key detections are explicitly marked `iacLeakedKeyChallenge` in the pinned source and remain training fixtures. The source-embedded JWT signing key is a distinct, actionable case already recorded as [SL-008](../assessments/juice-shop/findings/SL-008.md). The crAPI private-key detections are keys shipped with the public training application's TLS certificate files. They are real key material, so they must never be reused for a trusted deployment; this lab's local synthetic-data setup does not establish exposure of a private production credential. The bundled Postman JWTs likewise belong to the training collection and should not be reused outside the lab.

The historical Code Climate entry is the sole candidate that cannot be closed from repository evidence. It is absent from the pinned current tree. Its current validity, ownership, and any needed revocation require the original service owner; this lab will not test an external service. It is classified and retained as a follow-up, not counted as a validated application vulnerability or a false positive.

## Current source cross-check

On 2027-01-01, `gitleaks dir` ran with `--redact --report-format json --exit-code 0` against each pinned checkout. The ignored reports are `reports/raw/day3/gitleaks-juice-shop-current.json` and `reports/raw/day3/gitleaks-crapi-current.json`. Juice Shop had 74 current-tree candidates: 59 generic API key, 12 JWT, and 3 private-key matches. crAPI had 11: 4 JWT, 6 private-key, and 1 PKCS#12 file match. The PKCS#12 bundle is part of the same public demo TLS material. These counts are **separate from** the 242 history entries and must not be added to them. A path existing at the pinned commit does not prove that a historical value is still present; the row register states only path presence.

## Decision boundary

Gitleaks detects credential-shaped material; it cannot determine whether a test token can authenticate, whether a public key is trusted, or whether a historical external token was revoked. No candidate from tutorial scanner fixtures was counted as an application finding. Do not publish raw scanner reports or use any detected value against a service. Reassess demo keys if a future deployment uses them beyond this local training lab.
