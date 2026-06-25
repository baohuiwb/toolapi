#!/bin/bash
set -euo pipefail
echo "=== Public versions ==="
curl -sS "https://toolapi.org/discover.json" | python3 -c "import sys,json; d=json.load(sys.stdin); print('discover', d.get('version'))"
curl -sS "https://toolapi.org/.well-known/mcp/server-card.json" | python3 -c "import sys,json; d=json.load(sys.stdin); print('server-card', d.get('version'))"
curl -sS -o /dev/null -w "status.html HTTP %{http_code}\n" "https://toolapi.org/status.html"
curl -sS -o /dev/null -w "zh-guide HTTP %{http_code}\n" "https://toolapi.org/guides/zh-toolapi-mcp-getting-started.html"
