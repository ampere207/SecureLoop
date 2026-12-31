#!/usr/bin/env bash
# Exercise native scanners using only throwaway local fixtures.
set -eu
work=$(mktemp -d)
trap 'if [[ -n ${server:-} ]]; then kill "$server" 2>/dev/null || true; fi; rm -rf "$work"' EXIT
cd "$work"
mkdir fixtures
export TRIVY_CACHE_DIR="${TRIVY_CACHE_DIR:-${XDG_CACHE_HOME:-$HOME/.cache}/trivy}"
export HOME="$work" SEMGREP_SEND_METRICS=off SEMGREP_ENABLE_VERSION_CHECK=0
echo 'print("secureloop")' > fixtures/test.py
cat > rule.yml <<'RULE'
rules:
  - id: smoke
    languages: [python]
    severity: INFO
    message: Synthetic marker
    pattern: print("secureloop")
RULE
semgrep scan --quiet --config rule.yml --json fixtures > semgrep.json
python3 -c 'import json; assert len(json.load(open("semgrep.json"))["results"]) == 1'
echo "Semgrep passed"

echo 'SECURELOOP_SYNTHETIC_MARKER' > fixtures/test.txt
cat > test.toml <<'RULE'
[[rules]]
id = "smoke"
description = "Synthetic marker"
regex = 'SECURELOOP_SYNTHETIC_MARKER'
RULE
gitleaks dir --no-banner --config test.toml --exit-code 0 --report-path leaks.json fixtures
python3 -c 'import json; assert json.load(open("leaks.json"))[0]["RuleID"] == "smoke"'
echo "Gitleaks passed"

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
      - url: "$url/test.txt"
        method: GET
        responseCode: 200
PLAN
timeout 90 zaproxy -cmd -dir "$work/zap" -autorun "$work/plan.yaml" > zap.log 2>&1 || { tail -20 zap.log; exit 1; }
grep -q 'GET /test.txt HTTP/.* 200' requests
echo "ZAP passed"

cat > fixtures/package-lock.json <<'JSON'
{"name":"fixture","version":"1.0.0","lockfileVersion":2,"packages":{"":{"dependencies":{"lodash":"4.17.21"}},"node_modules/lodash":{"version":"4.17.21"}}}
JSON
trivy fs --quiet --offline-scan --skip-db-update --scanners vuln --list-all-pkgs --format json fixtures > trivy.json
python3 -c 'import json; assert any(p["Name"]=="lodash" for r in json.load(open("trivy.json"))["Results"] for p in r.get("Packages", []))'
echo "Trivy passed"
