#!/bin/bash
# Hot-update all Python modules on 7 VPS
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
[[ -f "$DIR/deploy.local.env" ]] && set -a && source "$DIR/deploy.local.env" && set +a
VPS_PASS="${VPS_PASS:?Set VPS_PASS in deploy.local.env}"

for spec in cron:101.91.166.23 json:101.91.211.160 remote:203.33.214.114 time:140.246.12.16 hash:140.246.61.219 regex:101.91.161.1 hub:140.246.38.7; do
  site="${spec%%:*}"
  ip="${spec##*:}"
  echo "=== update $site @ $ip ==="
  for f in main.py tool_registry.py mcp_transport.py mcp_discovery.py gateway.py hub_pages.py llms_full.py reference_data.py ai_catalog.py devutils_extra.py convert_extra.py cron_extra.py ip_geo.py format_extra.py uuid_extra.py json_extra.py regex_extra.py requirements.txt MCP-REGISTRY.md; do
    sshpass -p "$VPS_PASS" scp -F /dev/null -o StrictHostKeyChecking=no "$DIR/app/$f" root@"$ip":/opt/toolapi/"$f"
  done
  sshpass -p "$VPS_PASS" scp -F /dev/null -o StrictHostKeyChecking=no -r "$DIR/app/schemas" root@"$ip":/opt/toolapi/
  sshpass -p "$VPS_PASS" ssh -F /dev/null -o StrictHostKeyChecking=no root@"$ip" \
    "export PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple; /opt/toolapi/venv/bin/pip install -q -r /opt/toolapi/requirements.txt --default-timeout=120; systemctl restart toolapi-${site}; sleep 2; curl -s --max-time 5 http://127.0.0.1:8080/mcp"
  echo
  sleep 1
done
echo "Done."
