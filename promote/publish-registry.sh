#!/bin/bash
# Publish ToolAPI to official MCP Registry (requires one-time DNS verification).
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
JSON="$DIR/server.json"

echo "=== MCP Registry publish ==="
echo "Prerequisite: mcp-publisher login with DNS verify for org.toolapi on toolapi.org"
echo

if ! command -v mcp-publisher >/dev/null 2>&1; then
  echo "Install: npm install -g @modelcontextprotocol/mcp-publisher"
  exit 1
fi

echo "=== validate ==="
mcp-publisher validate "$JSON"

echo
echo "=== publish (run when ready) ==="
echo "mcp-publisher publish $JSON"
echo
echo "Manual: Smithery → https://smithery.ai/new → URL https://toolapi.org/mcp"
