#!/bin/bash
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
[[ -f "$DIR/deploy.local.env" ]] && set -a && source "$DIR/deploy.local.env" && set +a
VPS_PASS="${VPS_PASS:?Set VPS_PASS in deploy.local.env}"
SRC="${SRC:?Set SRC host IP}"
DST="${DST:?Set DST host IP}"
sshpass -p "$VPS_PASS" ssh -F /dev/null -o StrictHostKeyChecking=no root@$SRC "wc -c /usr/local/bin/cloudflared"
sshpass -p "$VPS_PASS" ssh -F /dev/null -o StrictHostKeyChecking=no root@$SRC "cat /usr/local/bin/cloudflared" | \
  sshpass -p "$VPS_PASS" ssh -F /dev/null -o StrictHostKeyChecking=no root@$DST "cat > /usr/local/bin/cloudflared && chmod +x /usr/local/bin/cloudflared"
sshpass -p "$VPS_PASS" ssh -F /dev/null -o StrictHostKeyChecking=no root@$DST "wc -c /usr/local/bin/cloudflared; cloudflared --version"
cat > /tmp/cf.service <<'EOF'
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
EOF
sshpass -p "$VPS_PASS" scp -F /dev/null -o StrictHostKeyChecking=no /tmp/cf.service root@$DST:/etc/systemd/system/cloudflared.service
sshpass -p "$VPS_PASS" ssh -F /dev/null -o StrictHostKeyChecking=no root@$DST "ln -sf /usr/local/bin/cloudflared /usr/bin/cloudflared; systemctl daemon-reload; systemctl enable cloudflared; systemctl restart cloudflared; sleep 3; systemctl is-active cloudflared"
