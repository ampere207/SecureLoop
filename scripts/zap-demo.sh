#!/usr/bin/env bash
# Exercise native scanners using only throwaway local fixtures.
set -eu
work=$(mktemp -d)
trap 'if [[ -n ${server:-} ]]; then kill "$server" 2>/dev/null || true; fi; rm -rf "$work"' EXIT
cd "$work"
mkdir fixtures
output="$OLDPWD/reports/raw/fixtures"
mkdir -p "$output"
echo '<!doctype html><title>SecureLoop</title><p>Training page</p>' > fixtures/lesson.html
python3 -u - <<'PY' > port 2> requests &
from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler
server = HTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory="fixtures"))
print(server.server_port)
server.serve_forever()
PY
server=$!
for i in {1..50}; do [[ -s port ]] && break; sleep .1; done
[[ -s port ]] || { cat requests; exit 1; }
url="http://127.0.0.1:$(cat port)"
cat > plan.yaml <<PLAN
env:
  contexts:
    - name: smoke
      urls: ["$url"]
jobs:
  - type: requestor
    requests:
      - url: "$url/lesson.html"
        method: GET
        responseCode: 200
  - type: passiveScan-wait
  - type: report
    parameters:
      template: traditional-json
      reportDir: "$work"
      reportFile: lesson.json
PLAN
timeout 90 zaproxy -cmd -dir "$work/zap" -autorun "$work/plan.yaml" > zap.log 2>&1 || { tail -20 zap.log; exit 1; }
grep -q 'GET /lesson.html HTTP/.* 200' requests
python3 - "$url" <<'PYTHON'
import json, sys
with open("lesson.json") as f:
    site = next(s for s in json.load(f)["site"] if s["@name"] == sys.argv[1])
print("GET /lesson.html returned 200")
for alert in site["alerts"]:
    print(alert["riskdesc"], alert["alert"])
PYTHON
cp lesson.json "$output/zap.json"
echo "Saved reports/raw/fixtures/zap.json"
