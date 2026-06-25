#!/bin/bash
# Install fail2ban on all 7 ToolAPI VPS from 189 (SSH key to root).
set -euo pipefail
cd ~/toolapi

# Resolve wzm.show for master whitelist (fallback to known IP)
MASTER_IP=$(getent ahosts wzm.show 2>/dev/null | awk '/STREAM/ {print $1; exit}')
if [[ -z "${MASTER_IP}" ]]; then
  MASTER_IP=$(python3 -c "import socket; print(socket.gethostbyname('wzm.show'))" 2>/dev/null || echo "180.157.120.33")
fi
echo "Master whitelist IP (wzm.show): ${MASTER_IP}"

VPS=(
  cron:101.91.166.23
  json:101.91.211.160
  remote:203.33.214.114
  time:140.246.12.16
  hash:140.246.61.219
  regex:101.91.161.1
  hub:140.246.38.7
)

for spec in "${VPS[@]}"; do
  site="${spec%%:*}"
  ip="${spec##*:}"
  echo "=== fail2ban @ $site ($ip) ==="
  scp -F /dev/null -o StrictHostKeyChecking=no ops/install-fail2ban.sh "root@${ip}:/tmp/install-fail2ban.sh" || {
    echo "FAIL scp $site"; continue
  }
  ssh -F /dev/null -o StrictHostKeyChecking=no -o ConnectTimeout=20 "root@${ip}" \
    "chmod +x /tmp/install-fail2ban.sh && MASTER_IP='${MASTER_IP}' bash /tmp/install-fail2ban.sh" || echo "FAIL $site"
  sleep 1
done
echo Done.
