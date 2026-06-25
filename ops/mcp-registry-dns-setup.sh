#!/bin/bash
# Generate Ed25519 key + Cloudflare DNS TXT for MCP Registry (toolapi.org)
set -euo pipefail
DOMAIN="${DOMAIN:-toolapi.org}"
KEY_DIR="${KEY_DIR:-$HOME/.toolapi-mcp-registry}"
KEY_PEM="$KEY_DIR/key.pem"

if [[ -f "$HOME/.cloudflare.env" ]]; then
  set -a
  # shellcheck disable=SC1091
  source "$HOME/.cloudflare.env"
  set +a
fi

mkdir -p "$KEY_DIR"
chmod 700 "$KEY_DIR"

if [[ ! -f "$KEY_PEM" ]]; then
  openssl genpkey -algorithm Ed25519 -out "$KEY_PEM"
  chmod 600 "$KEY_PEM"
  echo "Generated $KEY_PEM"
fi

PUBLIC_KEY=$(openssl pkey -in "$KEY_PEM" -pubout -outform DER | tail -c 32 | base64 -w0 2>/dev/null || openssl pkey -in "$KEY_PEM" -pubout -outform DER | tail -c 32 | base64)
TXT_VALUE="v=MCPv1; k=ed25519; p=${PUBLIC_KEY}"
PRIVATE_KEY=$(openssl pkey -in "$KEY_PEM" -noout -text | grep -A3 "priv:" | tail -n +2 | tr -d ' :\n')

echo "=== MCP Registry DNS TXT for $DOMAIN ==="
echo "Record: $DOMAIN TXT"
echo "Value:  $TXT_VALUE"
echo
echo "PRIVATE_KEY (for mcp-publisher login):"
echo "$PRIVATE_KEY"
echo

if [[ -z "${CLOUDFLARE_API_TOKEN:-}" ]]; then
  echo "Set CLOUDFLARE_API_TOKEN to auto-add DNS record"
  exit 0
fi

API="https://api.cloudflare.com/client/v4"
ZONE=$(curl -s -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" "$API/zones?name=$DOMAIN" | python3 -c "import json,sys; print(json.load(sys.stdin)['result'][0]['id'])")
NAME="$DOMAIN"

# Remove stale MCPv1 TXT records on apex
EXISTING=$(curl -s -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" "$API/zones/$ZONE/dns_records?type=TXT&name=$NAME")
echo "$EXISTING" | python3 -c "
import json,sys
d=json.load(sys.stdin)
for r in d.get('result',[]):
    if 'MCPv1' in r.get('content',''):
        print(r['id'])
" | while read -r rid; do
  [[ -n "$rid" ]] && curl -s -X DELETE -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" "$API/zones/$ZONE/dns_records/$rid" >/dev/null && echo "Removed old TXT $rid"
done

BODY=$(python3 -c "import json; print(json.dumps({'type':'TXT','name':'$NAME','content':'$TXT_VALUE','ttl':120}))")
RESP=$(curl -s -X POST -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" -H "Content-Type: application/json" -d "$BODY" "$API/zones/$ZONE/dns_records")
echo "$RESP" | python3 -c "import json,sys; d=json.load(sys.stdin); print('DNS add:', d.get('success'), d.get('errors'))"

echo "Wait 2-5 min for DNS propagation, then:"
echo "  mcp-publisher login dns --domain $DOMAIN --private-key '<hex above>'"
echo "  mcp-publisher publish ~/toolapi/promote/server.json"
