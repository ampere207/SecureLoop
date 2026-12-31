# OWASP crAPI

Use an external [OWASP crAPI](https://github.com/OWASP/crAPI) checkout or extracted archive. The default location is `~/security-home-lab/crapi/crAPI-main`. To prepare a separate copy, run from the SecureLoop root in Bash.

```sh
export CRAPI_DIR="$HOME/secureloop-targets/crAPI"
git clone https://github.com/OWASP/crAPI.git "$CRAPI_DIR"
git -C "$CRAPI_DIR" checkout --detach 700f03d12a392d9e408260b4beae72ed02a4a1a4
make setup
make crapi
```

Keep CRAPI_DIR exported through shutdown. Compose merges the upstream deploy/docker/docker-compose.yml with our override. Stop any competing listeners on the same ports first.

- Web UI at http://127.0.0.1:8888 and HTTPS on 8443
- MailHog at http://127.0.0.1:8025

Run `make shutdown` to remove lab containers and networks while keeping data.
