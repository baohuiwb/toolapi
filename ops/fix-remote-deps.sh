#!/bin/bash
set -euo pipefail
ssh -F /dev/null -o StrictHostKeyChecking=no root@203.33.214.114 bash -s <<'EOS'
set -euo pipefail
export PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple
/opt/toolapi/venv/bin/pip install -q html2text markdown
systemctl restart toolapi-remote
sleep 4
curl -s http://127.0.0.1:8080/api/health
EOS
