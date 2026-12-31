"""Verify both local source trees against the Day 1 pins without network access."""
import os
import subprocess
from pathlib import Path

import yaml

targets = yaml.safe_load(Path("lab/targets.yml").read_text())
for name, target in targets.items():
    directory = Path.home() / "secureloop-targets" / target["fork"].split("/")[-1]
    directory = Path(os.environ.get(name.upper().replace("-", "_") + "_DIR", directory))

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=directory, text=True).strip()

    for remote, key in (("origin", "fork"), ("upstream", "upstream")):
        if git("remote", "get-url", remote).removesuffix(".git") != target[key]:
            raise SystemExit(f"{name}: unexpected {remote} URL")
    for ref in ("HEAD", "origin/secureloop-baseline"):
        if git("rev-parse", ref) != target["commit"]:
            raise SystemExit(f"{name}: {ref} differs from the assessment pin")
    if git("rev-parse", "--is-shallow-repository") != "false" or git("status", "--porcelain"):
        raise SystemExit(f"{name}: baseline requires a clean checkout with history")
    print(f"{name}: verified {target['commit'][:12]}")
