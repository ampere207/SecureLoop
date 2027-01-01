# SecureLoop

A local Application Security and DevSecOps lab for tracing findings from assessment through remediation, regression testing and CI enforcement.

**Day 1 · Infrastructure.** No assessment results have been recorded yet.

## Run locally

Use Docker Desktop with Linux containers, Docker Compose supporting `!override` (2.24.4+), Git and Make. Follow the [source and native scanner setup](docs/setup.md) first. [Juice Shop](lab/juice-shop/README.md) runs independently.

```sh
make check-sources # verify clean source trees against both pins
make check-tools # test scanners on temporary fixtures
make setup       # validate Docker and both Compose configurations
make juice-shop  # http://127.0.0.1:3000
make shutdown    # retain database volumes
make crapi       # http://127.0.0.1:8888
make shutdown
```

Allow time for service health checks. Run one target at a time and use synthetic data only. Keep ports local and disable public forwarding.

## Repository guide

- [Scope](docs/scope.md) and [architecture](docs/architecture.md) describe the engagement and isolation boundaries.
- [Targets](lab/targets.yml) records upstream revisions. Compose files pin runtime images by digest.
- `config/`, `scripts/`, `tests/security/` and `.github/workflows/` are reserved for scanner configuration, reporting, shared checks and CI.
- `assessments/`, `remediation/`, `reports/` and `policies/` will hold reviewed evidence and security decisions.

Keep raw output under ignored `reports/raw/`. Review and redact evidence before committing.

See the [Day 2 exercise results](reports/day-2.md) for the four fixture checks and remaining assessment work.
