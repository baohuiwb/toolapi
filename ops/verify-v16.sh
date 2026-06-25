#!/bin/bash
curl -s --max-time 35 https://toolapi.org/api/status | python3 -m json.tool | head -25
echo "--- batch ---"
curl -s -X POST --max-time 20 https://toolapi.org/api/v1/tools/batch \
  -H 'Content-Type: application/json' \
  -d '{"calls":[{"name":"hash_md5","arguments":{"text":"hi"}},{"name":"hash_sha256","arguments":{"text":"hi"}}]}'
