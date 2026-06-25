#!/bin/bash
# Unified public + tool verification for v1.9.1
set -uo pipefail
BASE="${BASE:-https://toolapi.org}"
FAIL=0
SUMMARY="$HOME/toolapi/ops/last-verify.json"

check() {
  local path="$1"
  local expect="${2:-200}"
  local code
  code=$(curl -s -o /dev/null -w "%{http_code}" --max-time 20 "$BASE$path" || echo "000")
  if [[ "$code" == "$expect" ]]; then
    echo "OK  $path ($code)"
  else
    echo "FAIL $path ($code expected $expect)"
    FAIL=$((FAIL + 1))
  fi
}

echo "=== ToolAPI verify v1.9.1 ==="
check /api/health
check /for-ai.json
check /discover.json
check /humans.txt
check /index.html
check /workflows.json
check /pricing.json 302

VER=$(curl -s --max-time 20 "$BASE/api/health" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d.get('version',''))" 2>/dev/null || echo "")
TOOLS=$(curl -s --max-time 20 "$BASE/discover.json" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d.get('tools_count',0))" 2>/dev/null || echo "0")
STATUS=$(curl -s --max-time 25 "$BASE/api/status" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d.get('healthy',0), d.get('total',0))" 2>/dev/null || echo "0 0")

echo "version=$VER tools=$TOOLS healthy=$STATUS"

echo "=== tools ==="
curl -s -X POST --max-time 20 "$BASE/api/v1/tools/call" -H 'Content-Type: application/json' \
  --data-binary @/home/wzm/toolapi/ops/test-json-schema.json 2>/dev/null | head -c 120
echo
curl -s -X POST --max-time 20 "$BASE/api/v1/tools/call" -H 'Content-Type: application/json' \
  -d '{"name":"semver_satisfies_batch","arguments":{"checks":[{"id":"a","version":"2.1.0","range":"^2.0.0"}]}}' | head -c 120
echo

for sub in cron json time regex hash remote; do
  code=$(curl -s -o /dev/null -w "%{http_code}" --max-time 15 "https://${sub}.toolapi.org/api/health" || echo "000")
  if [[ "$code" == "200" ]]; then echo "OK  ${sub}.health ($code)"; else echo "FAIL ${sub}.health ($code)"; FAIL=$((FAIL + 1)); fi
  code=$(curl -s -o /dev/null -w "%{http_code}" --max-time 15 "https://${sub}.toolapi.org/index.html" || echo "000")
  if [[ "$code" == "200" ]]; then echo "OK  ${sub}.index ($code)"; else echo "FAIL ${sub}.index ($code)"; FAIL=$((FAIL + 1)); fi
done

python3 - <<PY
import json, os
h, t = "$STATUS".split()
json.dump({
  "version": "$VER",
  "tools_count": int("$TOOLS" or 0),
  "healthy": int(h or 0),
  "total": int(t or 0),
  "fail_count": $FAIL,
}, open(os.path.expanduser("$SUMMARY"), "w"))
PY

if [[ "$FAIL" -eq 0 ]]; then echo "ALL PASSED"; else echo "FAILED: $FAIL"; exit 1; fi
