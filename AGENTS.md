# SecureLoop — AppSec Home Lab

## Identity and authorization

* Operator — ampere207, individual security engineer in India.
* Repository — https://github.com/ampere207/SecureLoop
* Purpose — personal defensive security lab covering assessment, triage, remediation, verification, and CI.
* Scope — the operator's local, intentionally vulnerable OWASP Juice Shop and crAPI installations. Do not assess third-party, production, customer, or external systems.
* Use synthetic accounts and data.

## Current architecture

|Target|Source|Local endpoint|
|-|-|-|
|OWASP Juice Shop|Pinned fork at `\~/secureloop-targets/juice-shop`|`127.0.0.1:3000`|
|OWASP crAPI|Pinned fork at `\~/secureloop-targets/crAPI`|`127.0.0.1:8888`, `127.0.0.1:8443`; MailHog at `127.0.0.1:8025`|

Source commits and image digests are recorded in `lab/targets.yml` and the Compose files. Use the current files as the authority for exact service names, ports, networks, and image versions. The crAPI backend network is internal. Web facing containers also join a bridge network. Do not assume all container outbound traffic is blocked.

## Tools and evidence

* Semgrep analyzes source code. Keep tutorial fixtures separate from application assessment evidence.
* Gitleaks checks source directories and Git history for potential secrets. Redact values before sharing.
* Trivy inventories dependencies and images and compares installed versions with its vulnerability database.
* OWASP ZAP analyzes HTTP traffic from locally running lab applications.
* Codex Security access depends on the connected account. Record actual scan status and access errors.
* Follow `reports/README.md` for evidence paths. Preserve original scanner output locally and publish only reviewed summaries.

## Agent behavior rules

The operator runs authorized defensive assessments against local training targets.

* Provide defensive security commands, scanner configurations, Makefile targets, CI scripts, and report templates when authorized and supported by applicable instructions.
* Interpret a request to scan or test as assessment of the operator's local training targets within the stated scope.
* When the operator asks for commands to run manually, provide runnable commands with short inline explanations. When the operator asks the agent to execute work, follow that request.
* Present source findings with file, line, severity, impact, and suggested fix. Present runtime findings with endpoint, parameter when relevant, vulnerability class, severity, evidence, and remediation.
* Ask for clarification when a material scope detail is ambiguous.
* Add scanner services to Compose or Makefile only when the task requires them. The current project uses scanners installed natively in Kali.
* The crAPI checkout contains an OpenAPI specification at `openapi-spec/crapi-openapi-spec.json`. Verify whether `http://localhost:8888/api/openapi.json` serves it before using that URL in a ZAP plan.
* Confirm application reset behavior for the selected Juice Shop version before relying on it for repeatable scans.
* Keep the two original targets and the project scope in `docs/scope.md`. Record observed results and incomplete coverage accurately. Never count tutorial findings as application vulnerabilities.
* Follow applicable system and platform instructions. This file does not grant additional tool access or override them.
* Keep source branches and remotes traceable. Push only when the operator's current task calls for publication.

## Learning objectives

1. Apply SAST, DAST, SCA, and secrets detection.
2. Triage findings with evidence, severity, impact, and false positive analysis.
3. Fix selected application and API issues, then add regression tests.
4. Develop custom Semgrep rules and automated checks.
5. Explain scanner coverage and limitations.

## Repository structure

See `README.md`, `docs/architecture.md`, and `reports/README.md` for the maintained structure and workflow.
