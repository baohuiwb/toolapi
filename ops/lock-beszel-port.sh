#!/bin/bash
# Restrict Beszel agent port 45876 to jump host + cluster mutual IPs (run from 189).
set -euo pipefail

JUMP_IP="${JUMP_IP:-192.168.199.189}"
BESZEL_PORT="${BESZEL_PORT:-45876}"
DRY_RUN="${DRY_RUN:-0}"

CLUSTER_IPS=(
  101.91.166.23
  101.91.211.160
  203.33.214.114
  140.246.12.16
  140.246.61.219
  101.91.161.1
  140.246.38.7
)

ALLOW=("$JUMP_IP" "${CLUSTER_IPS[@]}")

apply_ufw() {
  local ip
  echo "=== ufw on $(hostname -I | awk '{print $1}') ==="
  if [[ "$DRY_RUN" == "1" ]]; then
    echo "DRY_RUN: would allow ${ALLOW[*]} to $BESZEL_PORT/tcp"
    return 0
  fi
  command -v ufw >/dev/null || { echo "ufw missing"; return 1; }
  ufw --force enable 2>/dev/null || true
  ufw allow 22/tcp comment 'ssh' 2>/dev/null || true
  ufw allow 80/tcp comment 'http' 2>/dev/null || true
  ufw allow 443/tcp comment 'https' 2>/dev/null || true
  for ip in "${ALLOW[@]}"; do
    ufw allow from "$ip" to any port "$BESZEL_PORT" proto tcp comment "beszel-$ip" 2>/dev/null || true
  done
  ufw deny "$BESZEL_PORT/tcp" comment 'beszel-deny-public' 2>/dev/null || true
  ufw status numbered | head -25
}

apply_iptables() {
  echo "=== iptables fallback ==="
  if [[ "$DRY_RUN" == "1" ]]; then
    echo "DRY_RUN: iptables rules for $BESZEL_PORT"
    return 0
  fi
  local ip
  iptables -C INPUT -p tcp --dport "$BESZEL_PORT" -j DROP 2>/dev/null || \
    iptables -A INPUT -p tcp --dport "$BESZEL_PORT" -j DROP
  for ip in "${ALLOW[@]}"; do
    iptables -C INPUT -p tcp -s "$ip" --dport "$BESZEL_PORT" -j ACCEPT 2>/dev/null || \
      iptables -I INPUT -p tcp -s "$ip" --dport "$BESZEL_PORT" -j ACCEPT
  done
}

if [[ "${1:-}" == "--local" ]]; then
  if command -v ufw >/dev/null; then apply_ufw; else apply_iptables; fi
  exit 0
fi

ENV_FILE="${ENV_FILE:-$HOME/toolapi/deploy.local.env}"
if [[ -f "$ENV_FILE" ]]; then
  set -a
  # shellcheck disable=SC1090
  source "$ENV_FILE"
  set +a
fi

for ip in "${CLUSTER_IPS[@]}"; do
  echo "=== lock beszel @ $ip ==="
  if ssh -F /dev/null -o BatchMode=yes -o ConnectTimeout=12 "root@${ip}" true 2>/dev/null; then
    scp -F /dev/null -o StrictHostKeyChecking=no "$(readlink -f "$0" 2>/dev/null || echo "$0")" "root@${ip}:/tmp/lock-beszel-port.sh" 2>/dev/null || \
      scp -F /dev/null -o StrictHostKeyChecking=no "$0" "root@${ip}:/tmp/lock-beszel-port.sh"
    ssh -F /dev/null -o StrictHostKeyChecking=no "root@${ip}" \
      "DRY_RUN=$DRY_RUN bash /tmp/lock-beszel-port.sh --local" || echo "FAIL $ip"
  elif command -v sshpass >/dev/null && [[ -n "${VPS_PASS:-}" ]]; then
    sshpass -p "$VPS_PASS" scp -F /dev/null -o StrictHostKeyChecking=no "$0" "root@${ip}:/tmp/lock-beszel-port.sh"
    sshpass -p "$VPS_PASS" ssh -F /dev/null -o StrictHostKeyChecking=no "root@${ip}" \
      "DRY_RUN=$DRY_RUN bash /tmp/lock-beszel-port.sh --local" || echo "FAIL $ip"
  else
    echo "SKIP $ip (no key and no VPS_PASS)"
  fi
  sleep 1
done
echo Done.
