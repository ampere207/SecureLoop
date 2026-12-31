# Day 1 setup

## Source repositories

Keep source outside the portfolio repository. On a fresh workstation, run these commands once in Bash. Each fork's default branch remains separate from the assessed revision.

```bash
mkdir -p "$HOME/secureloop-targets"
for upstream in juice-shop/juice-shop OWASP/crAPI; do
  name=${upstream#*/}
  dest="$HOME/secureloop-targets/$name"
  git clone --single-branch -b secureloop-baseline "https://github.com/ampere207/$name.git" "$dest" &&
    git -C "$dest" remote add upstream "https://github.com/$upstream.git"
done
```

Run `make check-sources` from SecureLoop to verify both local working trees, remotes and cached baseline refs against [targets.yml](../lab/targets.yml) before collecting evidence. Keep the baseline branches unchanged and branch from them for fixes. Each checkout includes the history reachable from the pinned commit.

## Native tools on Kali ARM64

| Tool | Verified installation | Smoke check |
| --- | --- | --- |
| Semgrep | 1.190.0 via pipx on Python 3.13 | Match a Python print statement with a temporary local rule |
| Gitleaks | Kali 8.26.0-1+b1 | Report one synthetic marker using a fixture-only rule |
| ZAP | Kali 2.17.1-0kali1 | Request a temporary loopback page through the Automation Framework and require HTTP 200 |
| Trivy | Kali 0.76.2-0kali1 | Load the local vulnerability database and identify a package in a synthetic npm lockfile |

For a fresh installation, use `sudo apt install gitleaks trivy zaproxy pipx python3-yaml` and `pipx install --python python3.13 semgrep`. Ensure `~/.local/bin` is on PATH. Check distribution versions with `dpkg-query -W gitleaks trivy zaproxy`. Package versions may change between snapshots.

From SecureLoop, run `make setup` to validate Docker and Compose. Run `make trivy-db` before the first check and to refresh the database. This command uses an empty temporary Docker configuration for anonymous access to the public registry, leaving Docker Desktop credentials unchanged.

Run `make check-tools` to exercise the four native commands. The Gitleaks warning about one leak is expected. The checks use temporary fixtures and do not assess either application. The database and full application histories can take several minutes to download.
