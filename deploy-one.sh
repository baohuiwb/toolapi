#!/bin/bash
# Deploy toolapi.org service to one VPS
# Usage: SITE=hub HOSTNAME_SUB=www bash deploy-one.sh
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
[[ -f "$DIR/deploy.local.env" ]] && set -a && source "$DIR/deploy.local.env" && set +a

SITE="${SITE:?SITE required}"
HOSTNAME_SUB="${HOSTNAME_SUB:-$SITE}"
DOMAIN="${DOMAIN:-toolapi.org}"
VPS_PASS="${VPS_PASS:?Set VPS_PASS in deploy.local.env}"
APP_DIR="/opt/toolapi"
SERVICE="toolapi-${SITE}"

case "$SITE" in
  hub)       IP="140.246.38.7"; HOSTNAME_SUB="www" ;;
  cron)      IP="101.91.166.23" ;;
  json)      IP="101.91.211.160" ;;
  remote)    IP="203.33.214.114" ;;
  time)      IP="140.246.12.16" ;;
  hash)      IP="140.246.61.219" ;;
  regex)     IP="101.91.161.1" ;;
  *) echo "Unknown SITE=$SITE"; exit 1 ;;
esac

echo "=== Deploy $SITE ($HOSTNAME_SUB.$DOMAIN) -> $IP ==="

TMP=/tmp/toolapi-deploy.tar.gz
tar czf "$TMP" -C "$(dirname "$0")" app

sshpass -p "$VPS_PASS" scp -F /dev/null -o StrictHostKeyChecking=no "$TMP" root@"$IP":/tmp/toolapi.tar.gz

sshpass -p "$VPS_PASS" ssh -F /dev/null -o StrictHostKeyChecking=no root@"$IP" \
  "SITE=$SITE DOMAIN=$DOMAIN HOSTNAME_SUB=$HOSTNAME_SUB APP_DIR=$APP_DIR SERVICE=$SERVICE bash -s" <<'REMOTE'
set -e
export DEBIAN_FRONTEND=noninteractive
APT_OPTS="-o APT::Update::Post-Invoke-Success::=/bin/true"
if [ -f /etc/apt/apt.conf.d/50command-not-found ]; then
  mv -f /etc/apt/apt.conf.d/50command-not-found /etc/apt/apt.conf.d/50command-not-found.bak
fi
apt-get $APT_OPTS update -qq
apt-get install -y -qq nginx python3 python3-venv python3-pip curl

PY=python3
if grep -q '18.04' /etc/os-release 2>/dev/null; then
  sed -i 's|http://[^ ]*archive.ubuntu.com/ubuntu|http://mirrors.tuna.tsinghua.edu.cn/ubuntu|g' /etc/apt/sources.list 2>/dev/null || true
  sed -i 's|http://[^ ]*security.ubuntu.com/ubuntu|http://mirrors.tuna.tsinghua.edu.cn/ubuntu|g' /etc/apt/sources.list 2>/dev/null || true
  apt-get $APT_OPTS update -qq
  apt-get install -y -qq software-properties-common
  add-apt-repository -y ppa:deadsnakes/ppa 2>/dev/null || true
  apt-get $APT_OPTS update -qq
  apt-get install -y -qq python3.8 python3.8-venv
  PY=python3.8
fi

mkdir -p $APP_DIR
tar xzf /tmp/toolapi.tar.gz -C $APP_DIR --strip-components=1

$PY -m venv $APP_DIR/venv
export PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple
$APP_DIR/venv/bin/pip install -q -U pip setuptools wheel --default-timeout=120
$APP_DIR/venv/bin/pip install -q -r $APP_DIR/requirements.txt --default-timeout=120

cat > /etc/systemd/system/${SERVICE}.service <<EOF
[Unit]
Description=ToolAPI $SITE
After=network.target

[Service]
Environment=SITE=$SITE
Environment=DOMAIN=$DOMAIN
Environment=HOSTNAME_SUB=$HOSTNAME_SUB
WorkingDirectory=$APP_DIR
ExecStart=$APP_DIR/venv/bin/uvicorn main:app --host 127.0.0.1 --port 8080
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

cat > /etc/nginx/sites-available/toolapi <<NGX
server {
    listen 127.0.0.1:8081;
    server_name _;
    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
    }
}
NGX

# nginx on 8081 optional backup; primary is uvicorn 8080 for cloudflared
ln -sf /etc/nginx/sites-available/toolapi /etc/nginx/sites-enabled/toolapi 2>/dev/null || true
rm -f /etc/nginx/sites-enabled/default 2>/dev/null || true

systemctl daemon-reload
systemctl enable ${SERVICE}
systemctl restart ${SERVICE}

# cloudflared install if missing (optional; do not block deploy)
if ! command -v cloudflared >/dev/null; then
  ARCH=$(dpkg --print-architecture)
  if curl -fsSL --connect-timeout 10 --max-time 45 -o /tmp/cloudflared.deb \
    "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-${ARCH}.deb"; then
    dpkg -i /tmp/cloudflared.deb || apt-get install -f -y -qq
  else
    echo "cloudflared download skipped (GitHub slow/unreachable)"
  fi
fi

mkdir -p /etc/cloudflared
if [ ! -f /etc/cloudflared/token ]; then
  echo "PLACEHOLDER" > /etc/cloudflared/token
fi

if command -v cloudflared >/dev/null; then
cat > /etc/systemd/system/cloudflared.service <<CFSVC
[Unit]
Description=Cloudflare Tunnel
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
EnvironmentFile=-/etc/cloudflared/env
ExecStart=/usr/bin/cloudflared tunnel --no-autoupdate run --token \${TUNNEL_TOKEN}
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
CFSVC

systemctl daemon-reload
if [ -f /etc/cloudflared/env ] && grep -q TUNNEL_TOKEN=ey /etc/cloudflared/env 2>/dev/null; then
  systemctl enable cloudflared
  systemctl restart cloudflared
else
  systemctl disable cloudflared 2>/dev/null || true
  echo "cloudflared: waiting for /etc/cloudflared/env with TUNNEL_TOKEN"
fi
else
  echo "cloudflared not installed; configure tunnel after manual install"
fi

sleep 2
curl -s http://127.0.0.1:8080/api/health
echo
REMOTE

echo "=== Done $SITE ==="
