#!/bin/bash
# Install fail2ban on a ToolAPI VPS with cluster + master whitelist.
# Safe for SSH management: whitelisted IPs are NEVER banned (ignoreip).
# Run as root on each node, or via ops/deploy-fail2ban-all.sh from 189.
set -euo pipefail

# Master control — wzm.show (re-resolve if IP changes)
MASTER_IP="${MASTER_IP:-180.157.120.33}"

# ToolAPI cluster public IPs (mutual SSH / deploy)
CLUSTER_IPS=(
  101.91.166.23    # cron
  101.91.211.160   # json
  203.33.214.114   # remote
  140.246.12.16    # time
  140.246.61.219   # hash
  101.91.161.1     # regex
  140.246.38.7     # hub
)

# Internal jump (189 management LAN)
JUMP_IP="${JUMP_IP:-192.168.199.189}"

IGNORE_IPS="127.0.0.1/8 ::1 ${MASTER_IP} ${JUMP_IP}"
for ip in "${CLUSTER_IPS[@]}"; do
  IGNORE_IPS+=" ${ip}"
done

echo "=== fail2ban install (ignoreip includes master ${MASTER_IP}) ==="

if command -v apt-get >/dev/null 2>&1; then
  export DEBIAN_FRONTEND=noninteractive
  apt-get update -qq
  apt-get install -y -qq fail2ban python3-pip || apt-get install -y -qq fail2ban
elif command -v yum >/dev/null 2>&1; then
  yum install -y fail2ban
else
  echo "Unsupported OS — install fail2ban manually"
  exit 1
fi

# Ubuntu 18 + Python 3.8: stock fail2ban 0.10.2 may SyntaxError — upgrade via pip
if ! fail2ban-server -t >/dev/null 2>&1; then
  echo "fail2ban config test failed — trying pip upgrade..."
  pip3 install -q --upgrade 'fail2ban>=1.0.0' 2>/dev/null || pip3 install -q fail2ban 2>/dev/null || true
  if ! command -v fail2ban-server >/dev/null 2>&1; then
    export DEBIAN_FRONTEND=noninteractive
    apt-get install -y -qq fail2ban python3-pip 2>/dev/null || true
    pip3 install -q --upgrade 'fail2ban>=1.0.0' 2>/dev/null || true
  fi
fi

mkdir -p /etc/fail2ban

# Ubuntu 18.04 等旧系统 journal 后端可能不可用，自动降级
BACKEND="systemd"
if fail2ban-server -V 2>/dev/null | grep -qE 'Fail2Ban v0\.10'; then
  BACKEND="polling"
fi
if ! journalctl -n 1 -u sshd --no-pager >/dev/null 2>&1 && ! journalctl -n 1 -u ssh --no-pager >/dev/null 2>&1; then
  BACKEND="polling"
fi
SSHD_LOG="/var/log/auth.log"
if [[ ! -f "$SSHD_LOG" ]]; then
  SSHD_LOG="/var/log/secure"
fi

cat > /etc/fail2ban/jail.local <<EOF
[DEFAULT]
# Whitelisted IPs are never banned — cluster + master control stay reachable on :22
ignoreip = ${IGNORE_IPS}
bantime  = 3600
findtime = 600
maxretry = 5
backend = ${BACKEND}

[sshd]
enabled = true
port = ssh
filter = sshd
logpath = ${SSHD_LOG}
maxretry = 5
bantime = 3600
EOF

systemctl enable fail2ban
systemctl restart fail2ban
sleep 2

if systemctl is-active --quiet fail2ban; then
  echo "fail2ban: active"
  fail2ban-client status sshd 2>/dev/null || fail2ban-client status
else
  echo "fail2ban: FAILED to start"
  systemctl status fail2ban --no-pager
  exit 1
fi

echo "ignoreip: ${IGNORE_IPS}"
