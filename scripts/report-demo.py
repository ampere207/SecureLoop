"""Generate and inspect one tutorial report without touching baseline evidence."""
import json
import os
import subprocess
import tempfile
from pathlib import Path

source = Path("config/semgrep/tutorial/example.py")
rule = source.with_name("print.yml")
output = Path("reports/raw/fixtures/semgrep-practice.json")
print(f"Input file: {source}\nRule: {rule}\nLooking for direct print calls.", flush=True)
with tempfile.TemporaryDirectory() as home:
    result = subprocess.run(
        ["semgrep", "scan", "--quiet", "--metrics=off", "--config", str(rule),
         "--json", str(source)],
        env=dict(os.environ, HOME=home, SEMGREP_ENABLE_VERSION_CHECK="0"),
        stdout=subprocess.PIPE, check=True,
    )
report = json.loads(result.stdout)
if report["errors"] or str(source) not in report["paths"]["scanned"]:
    raise SystemExit("Incomplete scan. Check the tutorial file and rule.")
output.parent.mkdir(parents=True, exist_ok=True)
output.write_bytes(result.stdout)
print(f"Saved {output}\nFiles checked: {len(report['paths']['scanned'])}")
print(f"Rule matches: {len(report['results'])} | Scanner errors: {len(report['errors'])}")
lines = source.read_text().splitlines()
for match in report["results"]:
    line = match["start"]["line"]
    print(f"Line {line} ({match['extra']['severity']}): {lines[line-1]}")
print("These are practice matches. No application baseline was changed.")
