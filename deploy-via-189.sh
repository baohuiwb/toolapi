#!/bin/bash
# Deploy hub via 189 jump host
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
[[ -f "$DIR/deploy.local.env" ]] && set -a && source "$DIR/deploy.local.env" && set +a
JUMP="${JUMP:?Set JUMP in deploy.local.env}"
JUMP_PASS="${JUMP_PASS:?Set JUMP_PASS in deploy.local.env}"
HUB="${HUB:-root@140.246.38.7}"
HUB_WZM="${HUB_WZM:-wzm@140.246.38.7}"

echo "=== sync to 189 ==="
sshpass -p "$JUMP_PASS" ssh -F /dev/null -o StrictHostKeyChecking=no "$JUMP" "mkdir -p ~/toolapi/app ~/toolapi/promote"

for f in main.py mcp_discovery.py gateway.py hub_pages.py sponsors_catalog.py agent_catalog.py agent_catalog_data.py manifest_cache.py dev_tools_extra.py ai_agent_extra.py json_schema_extra.py tool_registry.py mcp_transport.py llms_full.py reference_data.py ai_catalog.py \
  devutils_extra.py convert_extra.py cron_extra.py ip_geo.py format_extra.py uuid_extra.py json_extra.py regex_extra.py \
  requirements.txt MCP-REGISTRY.md; do
  sshpass -p "$JUMP_PASS" scp -F /dev/null -o StrictHostKeyChecking=no "$DIR/app/$f" "$JUMP:~/toolapi/app/$f"
done
sshpass -p "$JUMP_PASS" scp -F /dev/null -o StrictHostKeyChecking=no "$DIR/cloudflare_ai_rules.py" "$JUMP:~/toolapi/"
sshpass -p "$JUMP_PASS" scp -F /dev/null -o StrictHostKeyChecking=no -r "$DIR/app/schemas" "$JUMP:~/toolapi/app/schemas"
sshpass -p "$JUMP_PASS" scp -F /dev/null -o StrictHostKeyChecking=no -r "$DIR/app/static" "$JUMP:~/toolapi/app/static"
sshpass -p "$JUMP_PASS" scp -F /dev/null -o StrictHostKeyChecking=no -r "$DIR/promote" "$JUMP:~/toolapi/"

echo "=== deploy hub from 189 (key auth) ==="
sshpass -p "$JUMP_PASS" scp -F /dev/null -o StrictHostKeyChecking=no "$DIR/remote-deploy-hub.sh" "$JUMP:~/toolapi/remote-deploy-hub.sh"
sshpass -p "$JUMP_PASS" scp -F /dev/null -o StrictHostKeyChecking=no "$DIR/remote-deploy-all.sh" "$JUMP:~/toolapi/remote-deploy-all.sh"
sshpass -p "$JUMP_PASS" scp -F /dev/null -o StrictHostKeyChecking=no -r "$DIR/ops" "$JUMP:~/toolapi/ops"
sshpass -p "$JUMP_PASS" ssh -F /dev/null -o StrictHostKeyChecking=no "$JUMP" "bash ~/toolapi/remote-deploy-hub.sh"

echo "=== cloudflare rules ==="
sshpass -p "$JUMP_PASS" ssh -F /dev/null -o StrictHostKeyChecking=no "$JUMP" \
  "bash -lc 'source ~/.cloudflare.env && python3 ~/toolapi/cloudflare_ai_rules.py'" || echo "CF rules: check token"

echo "=== purge cache + indexnow ==="
sshpass -p "$JUMP_PASS" ssh -F /dev/null -o StrictHostKeyChecking=no "$JUMP" \
  "bash -lc 'source ~/.cloudflare.env && python3 ~/toolapi/ops/cf-purge-discovery.py && python3 ~/toolapi/ops/ping-indexnow.py'" || echo "purge/indexnow: check token"

echo "=== public check ==="
curl -s -o /dev/null -w "server-card %{http_code}\n" --max-time 25 https://toolapi.org/.well-known/mcp/server-card.json
curl -s -o /dev/null -w "tools.html %{http_code}\n" --max-time 25 https://toolapi.org/tools.html
curl -s -o /dev/null -w "ai.txt %{http_code}\n" --max-time 25 https://toolapi.org/ai.txt
