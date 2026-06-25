#!/bin/bash
echo "=== health ==="
curl -s --max-time 20 https://toolapi.org/api/health
echo
echo "=== sponsors ==="
curl -s --max-time 20 https://toolapi.org/sponsors.json | head -c 400
echo
echo "=== tools count ==="
curl -s --max-time 20 https://toolapi.org/for-ai.json | python3 -c "import json,sys; d=json.load(sys.stdin); print('tools', len(d.get('all_tools',[])), 'ver', d.get('version'))"
echo
echo "=== semver_compare ==="
curl -s -X POST --max-time 20 https://toolapi.org/api/v1/tools/call \
  -H 'Content-Type: application/json' \
  -d '{"name":"semver_compare","arguments":{"a":"1.2.3","b":"1.2.10"}}'
echo
