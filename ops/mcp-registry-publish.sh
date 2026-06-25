#!/bin/bash
# Full MCP Registry publish for ToolAPI (DNS auth on toolapi.org)
set -euo pipefail
DOMAIN="${DOMAIN:-toolapi.org}"
KEY_DIR="${KEY_DIR:-$HOME/.toolapi-mcp-registry}"
KEY_PEM="$KEY_DIR/key.pem"
PUBLISHER="${PUBLISHER:-$HOME/bin/mcp-publisher}"
SERVER_JSON="${SERVER_JSON:-$HOME/toolapi/promote/server.json}"

if [[ -f "$HOME/.cloudflare.env" ]]; then
  set -a
  # shellcheck disable=SC1091
  source "$HOME/.cloudflare.env"
  set +a
fi

if [[ ! -x "$PUBLISHER" ]]; then
  mkdir -p "$(dirname "$PUBLISHER")"
  curl -fsSL "https://github.com/modelcontextprotocol/registry/releases/latest/download/mcp-publisher_linux_amd64.tar.gz" \
    -o /tmp/mcp-publisher.tar.gz
  tar xzf /tmp/mcp-publisher.tar.gz -C /tmp mcp-publisher
  mv /tmp/mcp-publisher "$PUBLISHER"
  chmod +x "$PUBLISHER"
fi

if [[ ! -f "$KEY_PEM" ]]; then
  bash "$(dirname "$0")/mcp-registry-dns-setup.sh"
fi

PRIVATE_KEY=$(openssl pkey -in "$KEY_PEM" -noout -text | grep -A3 "priv:" | tail -n +2 | tr -d ' :\n')

echo "=== validate server.json ==="
"$PUBLISHER" validate "$SERVER_JSON" || "$PUBLISHER" publish --dry-run "$SERVER_JSON" 2>/dev/null || true

echo "=== login dns ==="
"$PUBLISHER" login dns --domain "$DOMAIN" --private-key "$PRIVATE_KEY"

echo "=== publish ==="
"$PUBLISHER" publish "$SERVER_JSON"

echo "=== verify ==="
curl -s "https://registry.modelcontextprotocol.io/v0.1/servers?search=org.toolapi" | python3 -m json.tool | head -40
