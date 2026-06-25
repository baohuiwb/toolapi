#!/bin/bash
# Copy VPS inventory pages to 189 portal (run from dev machine via 189 jump)
set -euo pipefail
TAPI_DIR="$(cd "$(dirname "$0")/.." && pwd)"
[[ -f "$TAPI_DIR/deploy.local.env" ]] && set -a && source "$TAPI_DIR/deploy.local.env" && set +a
DIR="$(cd "$(dirname "$0")/../.." && pwd)"
JUMP="${JUMP:?Set JUMP in deploy.local.env}"
JUMP_PASS="${JUMP_PASS:?Set JUMP_PASS in deploy.local.env}"
DEST="~/vps-manager/www/services"

sshpass -p "$JUMP_PASS" ssh -F /dev/null -o StrictHostKeyChecking=no "$JUMP" "mkdir -p $DEST"
sshpass -p "$JUMP_PASS" scp -F /dev/null -o StrictHostKeyChecking=no \
  "$DIR/vps-services.html" "$DIR/vps-services.json" \
  "$JUMP:$DEST/"

sshpass -p "$JUMP_PASS" ssh -F /dev/null -o StrictHostKeyChecking=no "$JUMP" bash -s <<'EOS'
set -euo pipefail
IDX=~/vps-manager/www/index.html
if [[ -f "$IDX" ]] && ! grep -q 'vps-services.html' "$IDX"; then
  sed -i 's|</body>|<p><a href="/services/vps-services.html">VPS 服务清单</a> · <a href="https://toolapi.org/index.html">ToolAPI</a></p></body>|' "$IDX" || true
fi
EOS

echo "Portal inventory: http://192.168.199.189:8400/services/vps-services.html"
