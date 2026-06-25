#!/bin/bash
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
[[ -f "$DIR/deploy.local.env" ]] && set -a && source "$DIR/deploy.local.env" && set +a
IP="${IP:-140.246.38.7}"
VPS_PASS="${VPS_PASS:?Set VPS_PASS in deploy.local.env}"

for f in main.py mcp_discovery.py tool_registry.py mcp_transport.py llms_full.py reference_data.py ai_catalog.py \
  devutils_extra.py convert_extra.py cron_extra.py ip_geo.py format_extra.py uuid_extra.py json_extra.py regex_extra.py \
  requirements.txt MCP-REGISTRY.md; do
  echo "scp $f"
  sshpass -p "$VPS_PASS" scp -F /dev/null -o StrictHostKeyChecking=no \
    "$DIR/app/$f" "root@${IP}:/opt/toolapi/$f"
done

sshpass -p "$VPS_PASS" scp -F /dev/null -o StrictHostKeyChecking=no -r \
  "$DIR/app/schemas" "root@${IP}:/opt/toolapi/"

sshpass -p "$VPS_PASS" ssh -F /dev/null -o StrictHostKeyChecking=no "root@${IP}" \
  "systemctl restart toolapi-hub; sleep 2; curl -s --max-time 8 http://127.0.0.1:8080/.well-known/mcp/server-card.json | python3 -c 'import json,sys; d=json.load(sys.stdin); print(len(d.get(\"tools\",[])), d.get(\"serverInfo\"))'"
