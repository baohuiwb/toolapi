#!/bin/bash
# Verify ToolAPI discovery endpoints and print promotion copy.
set -euo pipefail
BASE="${BASE:-https://toolapi.org}"

echo "=== ToolAPI promotion check ($BASE) ==="
echo

check() {
  local path="$1"
  local code
  code=$(curl -s -o /dev/null -w "%{http_code}" --max-time 15 "$BASE$path")
  if [[ "$code" == "200" ]]; then
    echo "OK  $path ($code)"
  else
    echo "FAIL $path ($code)"
  fi
}

for p in \
  /for-ai.json \
  /for-ai.txt \
  /discover.json \
  /humans.txt \
  /ai.txt \
  /index.html \
  /tools.html \
  /connect.html \
  /guides/cursor-mcp-setup.html \
  /workflows.json \
  /llms.txt \
  /.well-known/mcp.json \
  /.well-known/mcp/server-card.json \
  /MCP-REGISTRY.md \
  /api/health; do
  check "$p"
done

echo
echo "=== tools count (for-ai.json) ==="
curl -s --max-time 15 "$BASE/for-ai.json" | python3 -c "
import json,sys
d=json.load(sys.stdin)
print('tools:', len(d.get('all_tools',[])))
print('version:', d.get('version'))
"

echo
echo "=== discover.json ==="
curl -s --max-time 15 "$BASE/discover.json" | python3 -c "
import json,sys
d=json.load(sys.stdin)
print('schema:', d.get('schema'))
print('tools:', d.get('tools_count'))
print('workflows:', d.get('workflows_count'))
"

echo
echo "=== server-card tools count ==="
curl -s --max-time 15 "$BASE/.well-known/mcp/server-card.json" | python3 -c "
import json,sys
d=json.load(sys.stdin)
print('server:', d.get('serverInfo',{}).get('name'), d.get('serverInfo',{}).get('version'))
print('tools:', len(d.get('tools',[])))
print('prompts:', len(d.get('prompts',[])))
"

echo
echo "=== Copy-paste promotion block ==="
cat <<'EOF'
ToolAPI — https://toolapi.org
Free MCP server for AI agents (81 tools, 18 workflows, no API key).

Discover:  https://toolapi.org/discover.json
AI index:  https://toolapi.org/ai.txt
Manifest:  https://toolapi.org/for-ai.json
MCP SSE:   https://toolapi.org/sse
Workflows: https://toolapi.org/workflows.json
Tools:     https://toolapi.org/tools.html
Connect:   https://toolapi.org/connect.html
Humans:    https://toolapi.org/index.html
EOF

echo
echo "=== Manual submission URLs ==="
echo "Smithery:     https://smithery.ai/new  → URL: $BASE/mcp"
echo "MCP Registry: mcp-publisher publish promote/server.json (DNS verify toolapi.org)"
echo "PulseMCP:     hello@pulsemcp.com (see promote/pulsemcp-email.txt)"
echo "Awesome list: https://github.com/punkpeye/awesome-mcp-servers"
