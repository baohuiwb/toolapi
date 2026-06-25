#!/bin/bash
set -euo pipefail
HUB=140.246.38.7
echo "=== Hub origin $HUB:8080 ==="
ssh -F /dev/null -o StrictHostKeyChecking=no "root@${HUB}" 'python3 - <<PY
import json, urllib.request
for path in ("/discover.json", "/for-ai.json", "/.well-known/mcp/server-card.json", "/api/health"):
    d = json.load(urllib.request.urlopen("http://127.0.0.1:8080" + path, timeout=10))
    if path.endswith("server-card.json"):
        print(path, "serverInfo.version", d.get("serverInfo", {}).get("version"))
    elif path.endswith("health"):
        print(path, d.get("version"))
    else:
        print(path, d.get("version"))
PY'
