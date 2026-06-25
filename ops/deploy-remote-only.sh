#!/bin/bash
set -euo pipefail
cd ~/toolapi
tar czf /tmp/toolapi-all.tgz -C app \
  main.py mcp_discovery.py gateway.py hub_pages.py sponsors_catalog.py \
  agent_catalog.py agent_catalog_data.py \
  dev_tools_extra.py ai_agent_extra.py json_schema_extra.py \
  tool_registry.py mcp_transport.py llms_full.py reference_data.py ai_catalog.py \
  devutils_extra.py convert_extra.py cron_extra.py ip_geo.py format_extra.py uuid_extra.py \
  json_extra.py regex_extra.py requirements.txt schemas
scp -F /dev/null -o StrictHostKeyChecking=no /tmp/toolapi-all.tgz root@203.33.214.114:/tmp/toolapi-all.tgz
ssh -F /dev/null -o StrictHostKeyChecking=no root@203.33.214.114 \
  'mkdir -p /opt/toolapi/data && cd /opt/toolapi && tar xzf /tmp/toolapi-all.tgz && rm -f /tmp/toolapi-all.tgz && \
   export PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple && \
   /opt/toolapi/venv/bin/pip install -q -r requirements.txt --default-timeout=120 && \
   systemctl restart toolapi-remote && sleep 3 && curl -s http://127.0.0.1:8080/api/health'
