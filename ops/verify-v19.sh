#!/bin/bash
echo "=== v1.9.0 ==="
curl -s --max-time 25 https://toolapi.org/api/health
echo
curl -s --max-time 25 https://toolapi.org/for-ai.json | python3 /mnt/e/devapp/toolapi/ops/check-public.py
echo
echo "=== semver_satisfies_batch ==="
curl -s -X POST --max-time 20 https://toolapi.org/api/v1/tools/call -H 'Content-Type: application/json' \
  -d '{"name":"semver_satisfies_batch","arguments":{"checks":[{"id":"a","version":"2.1.0","range":"^2.0.0"},{"id":"b","version":"1.0.0","range":"^2.0.0"}]}}'
echo
echo "=== json_schema_validate ==="
curl -s -X POST --max-time 20 https://toolapi.org/api/v1/tools/call -H 'Content-Type: application/json' \
  --data-binary @/mnt/e/devapp/toolapi/ops/test-json-schema.json
echo
