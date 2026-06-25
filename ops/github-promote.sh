#!/bin/bash
# Create public GitHub repo + awesome-mcp-servers PR using GITHUB_TOKEN
set -euo pipefail
: "${GITHUB_TOKEN:?Set GITHUB_TOKEN (repo scope)}"
: "${GITHUB_USER:?Set GITHUB_USER}"

REPO_NAME="${REPO_NAME:-toolapi}"
API="https://api.github.com"
AUTH="Authorization: token $GITHUB_TOKEN"

echo "=== Create repo $GITHUB_USER/$REPO_NAME (if missing) ==="
STATUS=$(curl -s -o /tmp/repo.json -w "%{http_code}" -H "$AUTH" "$API/repos/$GITHUB_USER/$REPO_NAME")
if [[ "$STATUS" == "404" ]]; then
  curl -s -H "$AUTH" -H "Content-Type: application/json" \
    -d "{\"name\":\"$REPO_NAME\",\"description\":\"ToolAPI — free public MCP server (81 tools, 18 workflows)\",\"homepage\":\"https://toolapi.org\",\"public\":true}" \
    "$API/user/repos" | python3 -c "import json,sys; d=json.load(sys.stdin); print('created:', d.get('html_url', d.get('message')))"
else
  echo "Repo exists: $GITHUB_USER/$REPO_NAME"
fi

README="# ToolAPI

Free public MCP infrastructure for AI agents — **81 tools**, **18 workflows**, no API key.

- Homepage: https://toolapi.org/index.html
- MCP SSE: https://toolapi.org/sse
- Discover: https://toolapi.org/discover.json
- Connect: https://toolapi.org/connect.html

\`\`\`json
{\"mcpServers\":{\"toolapi\":{\"url\":\"https://toolapi.org/sse\"}}}
\`\`\`
"
B64=$(printf '%s' "$README" | base64 -w0 2>/dev/null || printf '%s' "$README" | base64)
curl -s -H "$AUTH" -H "Content-Type: application/json" \
  -d "{\"message\":\"Add README\",\"content\":\"$B64\"}" \
  "$API/repos/$GITHUB_USER/$REPO_NAME/contents/README.md" 2>/dev/null || echo "README may already exist"

echo
echo "=== Fork awesome-mcp-servers ==="
FORK=$(curl -s -H "$AUTH" -X POST "$API/repos/punkpeye/awesome-mcp-servers/forks")
FORK_REPO=$(echo "$FORK" | python3 -c "import json,sys; print(json.load(sys.stdin).get('full_name',''))" 2>/dev/null || true)
if [[ -z "$FORK_REPO" ]]; then
  FORK_REPO="$GITHUB_USER/awesome-mcp-servers"
fi
echo "Fork: $FORK_REPO"

sleep 3
SHA=$(curl -s -H "$AUTH" "$API/repos/$FORK_REPO/contents/README.md" | python3 -c "import json,sys; print(json.load(sys.stdin).get('sha',''))")
CONTENT=$(curl -s -H "$AUTH" "$API/repos/$FORK_REPO/contents/README.md" | python3 -c "import json,sys,base64; print(base64.b64decode(json.load(sys.stdin)['content']).decode())")
ENTRY='- [ToolAPI](https://toolapi.org) - Free public MCP server for AI agents — 81 tools, 18 workflows (cron, JSON Schema, semver, hash, regex, timezone, IP geo). No API key. SSE + HTTP. [Discover](https://toolapi.org/discover.json)'

if echo "$CONTENT" | grep -q 'toolapi.org'; then
  echo "ToolAPI already in README"
else
  NEW=$(printf '%s\n%s\n' "$ENTRY" "$CONTENT")
  NB64=$(printf '%s' "$NEW" | base64 -w0 2>/dev/null || printf '%s' "$NEW" | base64)
  curl -s -H "$AUTH" -H "Content-Type: application/json" \
    -d "{\"message\":\"Add ToolAPI free MCP server\",\"content\":\"$NB64\",\"sha\":\"$SHA\"}" \
    "$API/repos/$FORK_REPO/contents/README.md" | python3 -c "import json,sys; d=json.load(sys.stdin); print('commit:', d.get('commit',{}).get('html_url', d.get('message')))"
fi

echo
echo "=== Create PR ==="
BODY=$(cat <<EOF
## Summary
Adds **ToolAPI** — free public MCP server with 81 tools, 18 workflows, no API key.

- https://toolapi.org/index.html
- https://toolapi.org/discover.json
- https://toolapi.org/sse

## Test plan
- [x] curl discover.json tools_count 81
- [x] MCP tools/list returns 81 tools
EOF
)
curl -s -H "$AUTH" -H "Content-Type: application/json" \
  -d "{\"title\":\"Add ToolAPI — free MCP server (81 tools)\",\"head\":\"$GITHUB_USER:main\",\"base\":\"main\",\"body\":$(python3 -c "import json; print(json.dumps('''$BODY'''))")}" \
  "$API/repos/punkpeye/awesome-mcp-servers/pulls" | python3 -c "import json,sys; d=json.load(sys.stdin); print('PR:', d.get('html_url', d.get('message')))"

echo
echo "=== Update server.json repository URL ==="
echo "https://github.com/$GITHUB_USER/$REPO_NAME"
