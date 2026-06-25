#!/bin/bash
# Configure toolapi.org on Cloudflare: zone DNS + 7 tunnels + VPS cloudflared
# Usage: source ~/.cloudflare.env && bash cloudflare-setup.sh
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
[[ -f "$DIR/deploy.local.env" ]] && set -a && source "$DIR/deploy.local.env" && set +a

: "${CLOUDFLARE_API_TOKEN:?Set CLOUDFLARE_API_TOKEN}"
: "${CLOUDFLARE_ACCOUNT_ID:?Set CLOUDFLARE_ACCOUNT_ID}"
DOMAIN="${DOMAIN:-toolapi.org}"
VPS_PASS="${VPS_PASS:?Set VPS_PASS in deploy.local.env}"
API="https://api.cloudflare.com/client/v4"
HDR=(-H "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}" -H "Content-Type: application/json")

cf_api() {
  local method=$1 path=$2
  local body=${3:-}
  if [ -n "$body" ]; then
    curl -sS --max-time 60 -X "$method" "${API}${path}" "${HDR[@]}" -d "$body"
  else
    curl -sS --max-time 60 -X "$method" "${API}${path}" "${HDR[@]}"
  fi
}

echo "=== Verify API token ==="
verify=$(cf_api GET "/user/tokens/verify")
echo "$verify" | python3 -c "import sys,json; d=json.load(sys.stdin); sys.exit(0 if d.get('success') else 1)" || { echo "Token invalid: $verify"; exit 1; }
echo "Token OK"

echo "=== Find zone ${DOMAIN} ==="
zones=$(cf_api GET "/zones?name=${DOMAIN}")
ZONE_ID=$(echo "$zones" | python3 -c "import sys,json; r=json.load(sys.stdin); print(r['result'][0]['id'] if r.get('result') else '')")
if [ -z "$ZONE_ID" ]; then
  echo "Zone ${DOMAIN} not in account. Add domain in Cloudflare dashboard first."
  echo "$zones"
  exit 1
fi
echo "ZONE_ID=$ZONE_ID"

# site -> hostname (subdomain label)
SITES=(
  "hub:www"
  "cron:cron"
  "json:json"
  "remote:remote"
  "time:time"
  "hash:hash"
  "regex:regex"
)

case_site_ip() {
  case "$1" in
    hub) echo "140.246.38.7" ;;
    cron) echo "101.91.166.23" ;;
    json) echo "101.91.211.160" ;;
    remote) echo "203.33.214.114" ;;
    time) echo "140.246.12.16" ;;
    hash) echo "140.246.61.219" ;;
    regex) echo "101.91.161.1" ;;
  esac
}

hostname_for() {
  local sub=$1
  if [ "$sub" = "www" ]; then echo "${DOMAIN}"; else echo "${sub}.${DOMAIN}"; fi
}

upsert_cname() {
  local label=$1 tunnel_id=$2
  local fqdn
  if [ "$label" = "@" ]; then fqdn="${DOMAIN}"; else fqdn="${label}.${DOMAIN}"; fi
  local cname="${tunnel_id}.cfargotunnel.com"
  existing=$(cf_api GET "/zones/${ZONE_ID}/dns_records?type=CNAME&name=${fqdn}")
  rid=$(echo "$existing" | python3 -c "import sys,json; r=json.load(sys.stdin).get('result',[]); print(r[0]['id'] if r else '')")
  name_field=$label
  if [ "$label" = "@" ]; then name_field="${DOMAIN}"; fi
  payload=$(python3 -c "import json; print(json.dumps({'type':'CNAME','name':'$name_field','content':'$cname','proxied':True}))")
  if [ -n "$rid" ]; then
    cf_api PUT "/zones/${ZONE_ID}/dns_records/${rid}" "$payload" | python3 -c "import sys,json; d=json.load(sys.stdin); print('DNS update', d.get('success'), d.get('errors'))"
  else
    cf_api POST "/zones/${ZONE_ID}/dns_records" "$payload" | python3 -c "import sys,json; d=json.load(sys.stdin); print('DNS create', d.get('success'), d.get('errors'))"
  fi
}

for spec in "${SITES[@]}"; do
  SITE="${spec%%:*}"
  SUB="${spec##*:}"
  HOSTNAME=$(hostname_for "$SUB")
  IP=$(case_site_ip "$SITE")
  TUNNEL_NAME="toolapi-${SITE}"

  echo "=== Tunnel ${TUNNEL_NAME} -> ${HOSTNAME} (${IP}) ==="

  tunnels=$(cf_api GET "/accounts/${CLOUDFLARE_ACCOUNT_ID}/cfd_tunnel?name=${TUNNEL_NAME}")
  TUNNEL_ID=$(echo "$tunnels" | python3 -c "
import sys,json
r=json.load(sys.stdin).get('result',[])
for t in r:
  if t.get('name')==sys.argv[1]:
    print(t['id']); break
" "$TUNNEL_NAME")

  if [ -z "$TUNNEL_ID" ]; then
    created=$(cf_api POST "/accounts/${CLOUDFLARE_ACCOUNT_ID}/cfd_tunnel" "{\"name\":\"${TUNNEL_NAME}\",\"config_src\":\"cloudflare\"}")
    echo "$created" | python3 -c "import sys,json; d=json.load(sys.stdin); print('create', d.get('success'), d.get('errors'))"
    TUNNEL_ID=$(echo "$created" | python3 -c "import sys,json; print(json.load(sys.stdin)['result']['id'])")
    TUNNEL_TOKEN=$(echo "$created" | python3 -c "import sys,json; print(json.load(sys.stdin)['result']['token'])")
  else
    echo "Tunnel exists id=${TUNNEL_ID}"
    token_resp=$(cf_api POST "/accounts/${CLOUDFLARE_ACCOUNT_ID}/cfd_tunnel/${TUNNEL_ID}/token" "{}")
    TUNNEL_TOKEN=$(echo "$token_resp" | python3 -c "import sys,json; print(json.load(sys.stdin)['result'])")
  fi

  ingress_hostnames="[\"${HOSTNAME}\"]"
  dns_labels="$SUB"
  if [ "$SITE" = "hub" ]; then
    ingress_hostnames="[\"${DOMAIN}\",\"www.${DOMAIN}\"]"
    dns_labels="www @"
  fi

  ingress=$(python3 -c "
import json
hosts=json.loads('$ingress_hostnames')
ingress=[{'hostname':h,'service':'http://127.0.0.1:8080'} for h in hosts]
ingress.append({'service':'http_status:404'})
print(json.dumps({'config':{'ingress':ingress}}))
")
  cfg=$(cf_api PUT "/accounts/${CLOUDFLARE_ACCOUNT_ID}/cfd_tunnel/${TUNNEL_ID}/configurations" "$ingress")
  echo "$cfg" | python3 -c "import sys,json; d=json.load(sys.stdin); print('ingress', d.get('success'), d.get('errors'))"

  for label in $dns_labels; do
    upsert_cname "$label" "$TUNNEL_ID"
  done

  echo "=== Deploy cloudflared on ${IP} ==="
  sshpass -p "$VPS_PASS" ssh -F /dev/null -o StrictHostKeyChecking=no root@"$IP" bash -s <<REMOTE
set -e
mkdir -p /etc/cloudflared
echo "TUNNEL_TOKEN=${TUNNEL_TOKEN}" > /etc/cloudflared/env
chmod 600 /etc/cloudflared/env
if ! command -v cloudflared >/dev/null; then
  if [ -x /usr/local/bin/cloudflared ]; then ln -sf /usr/local/bin/cloudflared /usr/bin/cloudflared; fi
fi
if ! command -v cloudflared >/dev/null; then
  ARCH=\$(dpkg --print-architecture)
  curl -fsSL --connect-timeout 10 --max-time 120 -o /tmp/cloudflared.deb \
    "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-\${ARCH}.deb" || true
  if [ -f /tmp/cloudflared.deb ]; then dpkg -i /tmp/cloudflared.deb || apt-get install -f -y -qq; fi
fi
if command -v cloudflared >/dev/null; then
  cat > /etc/systemd/system/cloudflared.service <<'EOF'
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
EOF
  systemctl daemon-reload
  systemctl enable cloudflared
  systemctl restart cloudflared
  sleep 3
  systemctl is-active cloudflared
else
  echo "cloudflared missing on ${IP}; token saved in /etc/cloudflared/env"
fi
REMOTE

  echo "=== Done ${SITE} ==="
  sleep 2
done

echo "=== All tunnels configured for ${DOMAIN} ==="
