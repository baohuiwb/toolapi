#!/bin/bash
# Distribute 189 jump SSH public key to all 7 ToolAPI VPS (run ON 189 as wzm).
# Requires: sshpass, VPS_PASS in env or ~/toolapi/deploy.local.env on 189.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ENV_FILE="${ENV_FILE:-$HOME/toolapi/deploy.local.env}"
if [[ -f "$ENV_FILE" ]]; then
  set -a
  # shellcheck disable=SC1090
  source "$ENV_FILE"
  set +a
fi

VPS_PASS="${VPS_PASS:?Set VPS_PASS in deploy.local.env}"
JUMP_IP="${JUMP_IP:-192.168.199.189}"

VPS_IPS=(
  101.91.166.23    # cron
  101.91.211.160   # json
  203.33.214.114   # remote
  140.246.12.16    # time
  140.246.61.219   # hash
  101.91.161.1     # regex
  140.246.38.7     # hub
)

KEY="${HOME}/.ssh/id_ed25519"
if [[ ! -f "$KEY" ]]; then
  echo "Generating $KEY ..."
  ssh-keygen -t ed25519 -N "" -f "$KEY" -C "toolapi-jump-189"
fi
PUB="$(cat "${KEY}.pub")"
echo "Jump public key: ${PUB:0:40}..."

OK=0
FAIL=0
for ip in "${VPS_IPS[@]}"; do
  echo "=== $ip ==="
  if sshpass -p "$VPS_PASS" ssh -F /dev/null -o StrictHostKeyChecking=no -o ConnectTimeout=15 "root@${ip}" \
    "mkdir -p ~/.ssh && chmod 700 ~/.ssh && grep -qF '${PUB}' ~/.ssh/authorized_keys 2>/dev/null || echo '${PUB}' >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"; then
    if ssh -F /dev/null -o BatchMode=yes -o ConnectTimeout=10 "root@${ip}" echo "key_ok"; then
      echo "  OK (passwordless)"
      OK=$((OK + 1))
    else
      echo "  WARN: key installed but BatchMode failed"
      FAIL=$((FAIL + 1))
    fi
  else
    echo "  FAIL scp key"
    FAIL=$((FAIL + 1))
  fi
  sleep 1
done

echo
echo "Done: $OK ok, $FAIL failed (of ${#VPS_IPS[@]})"
echo "Windows: add your id_ed25519.pub to wzm@${JUMP_IP}:~/.ssh/authorized_keys"
echo "See ops/ssh-config.example for ProxyJump aliases."
[[ "$FAIL" -eq 0 ]]
