# OWASP crAPI

Use the [pinned fork checkout](../../docs/setup.md) at `~/secureloop-targets/crAPI`. For a different checkout, export `CRAPI_DIR` before running Make and keep it set through shutdown.

Compose merges the upstream deploy/docker/docker-compose.yml with our override. Stop any competing listeners on the same ports first.

- Web UI at http://127.0.0.1:8888 and HTTPS on 8443
- MailHog at http://127.0.0.1:8025

Run `make shutdown` to remove lab containers and networks while keeping data.
