#!/bin/bash
# Deploy app tarball to all 7 VPS from 189 (SSH key to root)
set -euo pipefail
cd ~/toolapi
VPS=(
  cron:101.91.166.23
  json:101.91.211.160
  remote:203.33.214.114
  time:140.246.12.16
  hash:140.246.61.219
  regex:101.91.161.1
  hub:140.246.38.7
)

tar czf /tmp/toolapi-all.tgz -C app \
  main.py mcp_discovery.py gateway.py hub_pages.py sponsors_catalog.py \
  agent_catalog.py agent_catalog_data.py manifest_cache.py \
  dev_tools_extra.py ai_agent_extra.py json_schema_extra.py \
  tool_registry.py mcp_transport.py llms_full.py reference_data.py ai_catalog.py \
  devutils_extra.py convert_extra.py cron_extra.py ip_geo.py format_extra.py uuid_extra.py \
  json_extra.py regex_extra.py toml_extra.py crypto_extra.py text_parse_extra.py cert_extra.py sql_extra.py \
  requirements.txt schemas static

for spec in "${VPS[@]}"; do
  site="${spec%%:*}"
  ip="${spec##*:}"
  echo "=== $site @ $ip ==="
  scp -F /dev/null -o StrictHostKeyChecking=no /tmp/toolapi-all.tgz "root@${ip}:/tmp/toolapi-all.tgz" || {
    echo "FAIL scp $site"; continue
  }
  ssh -F /dev/null -o StrictHostKeyChecking=no "root@${ip}" \
    "mkdir -p /opt/toolapi/data && cd /opt/toolapi && tar xzf /tmp/toolapi-all.tgz && rm -f /tmp/toolapi-all.tgz && \
     export PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple && \
     /opt/toolapi/venv/bin/pip install -q -r requirements.txt --default-timeout=120 && \
     systemctl restart toolapi-${site} && sleep 2 && curl -s --max-time 5 http://127.0.0.1:8080/api/health | head -c 100" || echo "FAIL $site"
  sleep 1
done
echo Done.
