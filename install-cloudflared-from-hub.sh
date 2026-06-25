#!/bin/bash
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
[[ -f "$DIR/deploy.local.env" ]] && set -a && source "$DIR/deploy.local.env" && set +a
VPS_PASS="${VPS_PASS:?Set VPS_PASS in deploy.local.env}"
HUB="${HUB:?Set HUB in deploy.local.env}"
: "${TARGET_IPS:?Set TARGET_IPS in deploy.local.env}"
CF_BIN=$(sshpass -p "$VPS_PASS" ssh -F /dev/null -o StrictHostKeyChecking=no root@$HUB "which cloudflared")
echo "Hub cloudflared: $CF_BIN"
for ip in $TARGET_IPS; do
  echo "=== $ip ==="
  sshpass -p "$VPS_PASS" ssh -F /dev/null -o StrictHostKeyChecking=no root@$HUB "cat $CF_BIN" | \
    sshpass -p "$VPS_PASS" ssh -F /dev/null -o StrictHostKeyChecking=no root@$ip \
    "cat > /usr/local/bin/cloudflared && chmod +x /usr/local/bin/cloudflared && ln -sf /usr/local/bin/cloudflared /usr/bin/cloudflared"
  sshpass -p "$VPS_PASS" ssh -F /dev/null -o StrictHostKeyChecking=no root@$ip bash -s <<'REMOTE'
if [ ! -f /etc/systemd/system/cloudflared.service ]; then
cat > /etc/systemd/system/cloudflared.service <<'SVC'
[Unit]
Description=Cloudflare Tunnel
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
EnvironmentFile=-/etc/cloudflared/env
ExecStart=/usr/bin/cloudflared tunnel --no-autoupdate run --token ${TUNNEL_TOKEN}
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
SVC
fi
systemctl daemon-reload
systemctl enable cloudflared
systemctl restart cloudflared
sleep 2
systemctl is-active cloudflared
REMOTE
done
