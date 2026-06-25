#!/bin/bash
ssh -F /dev/null -o StrictHostKeyChecking=no root@140.246.38.7 bash -s <<'EOS'
set -euo pipefail
cd /opt/toolapi
export PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple
/opt/toolapi/venv/bin/pip install -r requirements.txt --default-timeout=180
systemctl restart toolapi-hub
sleep 5
curl -s http://127.0.0.1:8080/api/health
EOS
