#!/bin/bash
set -euo pipefail
cd ~/toolapi
HUB=140.246.38.7
tar czf /tmp/toolapi-hub.tgz -C app \
  main.py mcp_discovery.py gateway.py hub_pages.py sponsors_catalog.py \
  agent_catalog.py agent_catalog_data.py manifest_cache.py \
  dev_tools_extra.py ai_agent_extra.py json_schema_extra.py \
  tool_registry.py mcp_transport.py llms_full.py reference_data.py ai_catalog.py \
  devutils_extra.py convert_extra.py cron_extra.py ip_geo.py format_extra.py uuid_extra.py json_extra.py regex_extra.py \
  toml_extra.py crypto_extra.py text_parse_extra.py cert_extra.py sql_extra.py \
  requirements.txt schemas static
scp -F /dev/null -o StrictHostKeyChecking=no /tmp/toolapi-hub.tgz "root@${HUB}:/tmp/toolapi-hub.tgz"
if [[ -f MCP-REGISTRY.md ]]; then
  scp -F /dev/null -o StrictHostKeyChecking=no MCP-REGISTRY.md "root@${HUB}:/opt/toolapi/MCP-REGISTRY.md"
fi
ssh -F /dev/null -o StrictHostKeyChecking=no "root@${HUB}" 'bash -s' <<'EOS'
set -euo pipefail
mkdir -p /opt/toolapi/data
cd /opt/toolapi
tar xzf /tmp/toolapi-hub.tgz
rm -f /tmp/toolapi-hub.tgz
export PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple
/opt/toolapi/venv/bin/pip install -q -r requirements.txt --default-timeout=120
systemctl restart toolapi-hub
sleep 5
python3 - <<'PY'
import json, urllib.request
d = json.load(urllib.request.urlopen("http://127.0.0.1:8080/api/health", timeout=10))
print("version", d.get("version"))
w = json.load(urllib.request.urlopen("http://127.0.0.1:8080/workflows.json", timeout=10))
print("workflows", w.get("count"))
PY
EOS
