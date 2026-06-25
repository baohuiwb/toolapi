#!/bin/bash
# Fix fail2ban on hash: Python 3.8 breaks fail2ban 0.10.2 (`async` keyword). Use python3.6.
set -euo pipefail

MASTER_IP="${MASTER_IP:-180.157.120.33}"

CLUSTER_IPS=(
  101.91.166.23
  101.91.211.160
  203.33.214.114
  140.246.12.16
  140.246.61.219
  101.91.161.1
  140.246.38.7
)
JUMP_IP="${JUMP_IP:-192.168.199.189}"
IGNORE_IPS="127.0.0.1/8 ::1 ${MASTER_IP} ${JUMP_IP}"
for ip in "${CLUSTER_IPS[@]}"; do
  IGNORE_IPS+=" ${ip}"
done

if ! command -v python3.6 >/dev/null 2>&1; then
  echo "python3.6 not found — cannot fix fail2ban 0.10.2 on this host"
  exit 1
fi

export DEBIAN_FRONTEND=noninteractive
apt-get install -y -qq fail2ban 2>/dev/null || true

systemctl stop fail2ban 2>/dev/null || true
systemctl reset-failed fail2ban 2>/dev/null || true

# Force fail2ban scripts to run under Python 3.6 (not default python3.8)
for bin in /usr/bin/fail2ban-server /usr/bin/fail2ban-client /usr/bin/fail2ban-regex; do
  if [[ -f "$bin" ]]; then
    sed -i '1s|^#!.*python3.*$|#!/usr/bin/python3.6|' "$bin"
  fi
done

mkdir -p /etc/fail2ban /etc/systemd/system/fail2ban.service.d

BACKEND="polling"
SSHD_LOG="/var/log/auth.log"
[[ -f "$SSHD_LOG" ]] || SSHD_LOG="/var/log/secure"

cat > /etc/fail2ban/jail.local <<EOF
[DEFAULT]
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

cat > /etc/systemd/system/fail2ban.service.d/python36.conf <<EOF
[Service]
ExecStart=
ExecStart=/usr/bin/python3.6 /usr/bin/fail2ban-server -xf start
ExecStop=/usr/bin/python3.6 /usr/bin/fail2ban-client stop
ExecReload=/usr/bin/python3.6 /usr/bin/fail2ban-client reload
EOF

/usr/bin/python3.6 /usr/bin/fail2ban-server -t
systemctl daemon-reload
systemctl enable fail2ban
systemctl restart fail2ban
sleep 2

if systemctl is-active --quiet fail2ban; then
  echo "fail2ban: active (python3.6)"
  /usr/bin/python3.6 /usr/bin/fail2ban-client status sshd
  echo "ignoreip: ${IGNORE_IPS}"
else
  echo "fail2ban: FAILED"
  systemctl status fail2ban --no-pager
  journalctl -u fail2ban -n 15 --no-pager
  exit 1
fi
