#!/bin/bash
# Check all ToolAPI AI-facing endpoints
set -uo pipefail
BASE="https://toolapi.org"
FAIL=0
PASS=0

check() {
  local url="$1"
  local label="$2"
  local expect="${3:-200}"
  local code
  code=$(curl -s -o /dev/null -w "%{http_code}" --max-time 20 "$url" || echo "000")
  if [[ "$code" == "$expect" ]]; then
    echo "OK   $label ($code)"
    PASS=$((PASS + 1))
  else
    echo "FAIL $label ($code expected $expect)"
    FAIL=$((FAIL + 1))
  fi
}

echo "========== Hub 集群 =========="
curl -s --max-time 25 "$BASE/api/status" | python3 -c "
import json,sys
d=json.load(sys.stdin)
print(f'overall={d.get(\"overall\")} healthy={d.get(\"healthy\")}/{d.get(\"total\")} version={d.get(\"version\")}')
for k,v in sorted(d.get('nodes',{}).items()):
    s=v.get('status','?')
    ver=v.get('health',{}).get('version','') if s=='ok' else v.get('error','')[:60]
    print(f'  {k}: {s} {ver}')
"

echo ""
echo "========== AI 发现端点 (hub) =========="
for path in \
  /for-ai.json /for-ai.txt /discover.json /humans.txt /ai.txt \
  /agent-guide.txt /cheatsheet.json /workflows.json \
  /examples.json /sponsors.json /llms.txt /llms-full.txt \
  /index.html /tools.html /connect.html \
  /guides/cursor-mcp-setup.html /guides/json-schema-validation-mcp.html \
  /guides/free-mcp-server-comparison.html \
  /openapi-index.json /schema.jsonld \
  /.well-known/mcp.json /.well-known/mcp/server-card.json \
  /.well-known/indexnow-key.txt \
  /MCP-REGISTRY.md /robots.txt /sitemap.xml; do
  check "$BASE$path" "$path"
done
check "$BASE/pricing.json" "/pricing.json (redirect)" 302

echo ""
echo "========== Manifest 内容 =========="
curl -s --max-time 20 "$BASE/for-ai.json" | python3 -c "
import json,sys
d=json.load(sys.stdin)
print(f'for-ai.json: version={d.get(\"version\")} tools={len(d.get(\"all_tools\",[]))} resources={d.get(\"mcp\",{}).get(\"resources_count\")}')
"
curl -s --max-time 20 "$BASE/discover.json" | python3 -c "
import json,sys
d=json.load(sys.stdin)
print(f'discover.json: version={d.get(\"version\")} tools={d.get(\"tools_count\")} workflows={d.get(\"workflows_count\")}')
"
curl -s --max-time 20 "$BASE/.well-known/mcp/server-card.json" | python3 -c "
import json,sys
d=json.load(sys.stdin)
print(f'server-card: version={d.get(\"serverInfo\",{}).get(\"version\")} tools={len(d.get(\"tools\",[]))} prompts={len(d.get(\"prompts\",[]))}')
"
curl -s --max-time 20 "$BASE/workflows.json" | python3 -c "
import json,sys
d=json.load(sys.stdin)
print(f'workflows.json: count={d.get(\"count\")}')
"

echo ""
echo "========== MCP 协议 =========="
MCP=$(curl -s --max-time 25 -X POST "$BASE/mcp" -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}')
echo "$MCP" | python3 -c "
import json,sys
d=json.load(sys.stdin)
tools=d.get('result',{}).get('tools',[])
print(f'tools/list: {len(tools)} tools')
if tools: print(f'  sample: {tools[0].get(\"name\")}')
" 2>/dev/null || echo "FAIL tools/list: $(echo "$MCP" | head -c 120)"

SSE_CODE=$(curl -s -o /dev/null -w "%{http_code}" --max-time 10 -H "Accept: text/event-stream" "$BASE/sse" || echo "000")
echo "SSE /sse: HTTP $SSE_CODE (200 or streaming OK)"

echo ""
echo "========== REST 工具调用 =========="
for payload in \
  '{"name":"hash_md5","arguments":{"text":"hello"}}' \
  '{"name":"semver_satisfies_batch","arguments":{"checks":[{"id":"a","version":"2.1.0","range":"^2.0.0"}]}}' \
  '{"name":"json_schema_validate","arguments":{"data":"{\"id\":\"1\"}","schema":"{\"type\":\"object\",\"required\":[\"id\"]}"}}'; do
  name=$(echo "$payload" | python3 -c "import json,sys; print(json.load(sys.stdin)['name'])")
  out=$(curl -s --max-time 20 -X POST "$BASE/api/v1/tools/call" -H 'Content-Type: application/json' -d "$payload")
  if echo "$out" | grep -qE 'result|valid|satisfies'; then
    echo "OK   $name"
    PASS=$((PASS + 1))
  else
    echo "FAIL $name: $(echo "$out" | head -c 100)"
    FAIL=$((FAIL + 1))
  fi
done

echo ""
echo "========== 子域 MCP + 健康 =========="
for sub in cron json remote time hash regex; do
  url="https://${sub}.toolapi.org"
  hcode=$(curl -s -o /dev/null -w "%{http_code}" --max-time 15 "$url/api/health" || echo "000")
  icode=$(curl -s -o /dev/null -w "%{http_code}" --max-time 15 "$url/index.html" || echo "000")
  mcode=$(curl -s -o /dev/null -w "%{http_code}" --max-time 10 "$url/sse" || echo "000")
  ver=$(curl -s --max-time 15 "$url/api/health" | python3 -c "import json,sys; print(json.load(sys.stdin).get('version','?'))" 2>/dev/null || echo "?")
  if [[ "$hcode" == "200" ]]; then
    echo "OK   ${sub}.toolapi.org health=$hcode index=$icode sse=$mcode v=$ver"
    PASS=$((PASS + 1))
  else
    echo "FAIL ${sub}.toolapi.org health=$hcode"
    FAIL=$((FAIL + 1))
  fi
done

echo ""
echo "========== 汇总 =========="
echo "通过: $PASS  失败: $FAIL"
[[ "$FAIL" -eq 0 ]] && echo "全部 AI 服务可用" || echo "存在不可用项，见上方 FAIL"
