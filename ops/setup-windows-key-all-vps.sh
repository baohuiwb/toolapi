#!/bin/bash
# Install Windows dev machine public key on all 7 ToolAPI VPS (run ON 189 as wzm).
# After this, from Windows: ssh -J wzm@192.168.199.189 root@<ip>
set -euo pipefail

ENV_FILE="${ENV_FILE:-$HOME/toolapi/deploy.local.env}"
if [[ -f "$ENV_FILE" ]]; then
  set -a
  # shellcheck disable=SC1090
  source "$ENV_FILE"
  set +a
fi

VPS_PASS="${VPS_PASS:?Set VPS_PASS}"

# Windows devapp-windows-admin (update if you regenerate local key)
WIN_PUB="${WIN_PUB:-ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIFSOGgA7mDcX5PzU6MTYxzwIupW49u6f4kr+PbI+GQ+g devapp-windows-admin}"

VPS_IPS=(
  101.91.166.23    # cron
  101.91.211.160   # json
  203.33.214.114   # remote
  140.246.12.16    # time
  140.246.61.219   # hash
  101.91.161.1     # regex
  140.246.38.7     # hub
)

OK=0
FAIL=0
for ip in "${VPS_IPS[@]}"; do
  echo "=== $ip ==="
  if sshpass -p "$VPS_PASS" ssh -F /dev/null -o StrictHostKeyChecking=no -o ConnectTimeout=15 "root@${ip}" \
    "mkdir -p ~/.ssh && chmod 700 ~/.ssh && grep -qF '${WIN_PUB}' ~/.ssh/authorized_keys 2>/dev/null || echo '${WIN_PUB}' >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"; then
    echo "  OK"
    OK=$((OK + 1))
  else
    echo "  FAIL"
    FAIL=$((FAIL + 1))
  fi
  sleep 1
done
echo "Done: $OK ok, $FAIL failed"
[[ "$FAIL" -eq 0 ]]
