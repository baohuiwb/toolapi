#!/bin/bash
# Verify toolapi.org cluster: local services + public HTTPS + cloudflared
set -uo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
[[ -f "$DIR/deploy.local.env" ]] && set -a && source "$DIR/deploy.local.env" && set +a
DOMAIN="${DOMAIN:-toolapi.org}"
VPS_PASS="${VPS_PASS:?Set VPS_PASS in deploy.local.env}"
CF_IP="${CF_IP:-104.21.50.215}"

SITES=(
  "hub:140.246.38.7:www"
  "cron:101.91.166.23:cron"
  "json:101.91.211.160:json"
  "remote:203.33.214.114:remote"
  "time:140.246.12.16:time"
  "hash:140.246.61.219:hash"
  "regex:101.91.161.1:regex"
)

PUBLIC_HOSTS=(
  "toolapi.org"
  "www.toolapi.org"
  "cron.toolapi.org"
  "json.toolapi.org"
  "remote.toolapi.org"
  "time.toolapi.org"
  "hash.toolapi.org"
  "regex.toolapi.org"
)

fail=0

echo "=== Local service + cloudflared ==="
for spec in "${SITES[@]}"; do
  IFS=: read -r site ip sub <<< "$spec"
  out=$(sshpass -p "$VPS_PASS" ssh -F /dev/null -o StrictHostKeyChecking=no -o ConnectTimeout=8 root@"$ip" \
    "systemctl is-active toolapi-${site} 2>/dev/null; systemctl is-active cloudflared 2>/dev/null; curl -s --max-time 3 http://127.0.0.1:8080/api/health" 2>/dev/null || echo "SSH_FAIL")
  echo "$site ($ip): $out"
  if ! echo "$out" | grep -q '"status":"ok"'; then fail=$((fail+1)); fi
done

echo ""
echo "=== Public HTTPS (resolve to CF) ==="
for host in "${PUBLIC_HOSTS[@]}"; do
  code=$(curl -sS -o /tmp/toolapi_chk.json -w "%{http_code}" --max-time 15 \
    --resolve "${host}:443:${CF_IP}" "https://${host}/api/health" 2>/dev/null || echo "000")
  body=$(cat /tmp/toolapi_chk.json 2>/dev/null | head -c 80)
  echo "$host HTTP $code $body"
  if [ "$code" != "200" ]; then fail=$((fail+1)); fi
done

echo ""
echo "=== Hub discovery + MCP ==="
for path in /for-ai.json /for-ai.txt /llms.txt /llms-full.txt /MCP-REGISTRY.md /schema.jsonld /.well-known/mcp.json /.well-known/mcp/server-card.json /mcp; do
  code=$(curl -sS -o /dev/null -w "%{http_code}" --max-time 15 \
    --resolve "toolapi.org:443:${CF_IP}" "https://toolapi.org${path}" 2>/dev/null || echo "000")
  echo "toolapi.org${path} -> $code"
  if [ "$code" != "200" ]; then fail=$((fail+1)); fi
done

echo ""
echo "=== MCP tools/list (streamable HTTP) ==="
mcp_out=$(curl -sS --max-time 15 --resolve "toolapi.org:443:${CF_IP}" \
  -X POST "https://toolapi.org/mcp" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}' 2>/dev/null || echo "FAIL")
echo "$mcp_out" | head -c 200
echo
if ! echo "$mcp_out" | grep -q 'cron_parse'; then fail=$((fail+1)); fi

mcp_call=$(curl -sS --max-time 15 --resolve "toolapi.org:443:${CF_IP}" \
  -X POST "https://toolapi.org/mcp" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"hash_md5","arguments":{"text":"hello"}}}' 2>/dev/null || echo "FAIL")
echo "tools/call hash_md5: $(echo "$mcp_call" | head -c 150)"
if ! echo "$mcp_call" | grep -q '5d41402abc4b2a76b9719d911017c592'; then fail=$((fail+1)); fi

echo ""
if [ "$fail" -eq 0 ]; then
  echo "ALL CHECKS PASSED"
else
  echo "FAILED: $fail checks"
  exit 1
fi
