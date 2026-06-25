#!/bin/bash
echo "=== v1.8.0 ==="
curl -s --max-time 25 https://toolapi.org/api/health
echo
curl -s --max-time 25 https://toolapi.org/for-ai.json | python3 -c "import json,sys; d=json.load(sys.stdin); print('tools',len(d['all_tools']),'resources',d['mcp']['resources_count'],'prompts',d['mcp'].get('prompts_count'))"
echo
echo "=== semver_satisfies ==="
curl -s -X POST --max-time 20 https://toolapi.org/api/v1/tools/call -H 'Content-Type: application/json' -d '{"name":"semver_satisfies","arguments":{"version":"2.1.0","range":"^2.0.0"}}'
echo
echo "=== workflows ==="
curl -s --max-time 20 https://toolapi.org/workflows.json | python3 -c "import json,sys; d=json.load(sys.stdin); print(len(d['workflows']),'workflows')"
echo
echo "=== MCP prompts ==="
curl -s -X POST --max-time 20 https://toolapi.org/mcp -H 'Content-Type: application/json' -d '{"jsonrpc":"2.0","id":1,"method":"prompts/list","params":{}}' | head -c 300
echo
