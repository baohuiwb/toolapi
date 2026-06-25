#!/bin/bash
# Copy VPS inventory + scripts catalog to 189 portal (run from dev machine)
set -euo pipefail
TAPI_DIR="$(cd "$(dirname "$0")/.." && pwd)"
DIR="$(cd "$(dirname "$0")/../.." && pwd)"

if [[ -f "$TAPI_DIR/deploy.local.env" ]] && command -v python3 >/dev/null 2>&1; then
  python3 "$TAPI_DIR/ops/sync-portal.py"
  exit $?
fi

# Fallback: pages only (no script files)
[[ -f "$TAPI_DIR/deploy.local.env" ]] && set -a && source "$TAPI_DIR/deploy.local.env" && set +a
JUMP="${JUMP:?Set JUMP in deploy.local.env}"
JUMP_PASS="${JUMP_PASS:?Set JUMP_PASS in deploy.local.env}"
DEST="~/vps-manager/www/services"

sshpass -p "$JUMP_PASS" ssh -F /dev/null -o StrictHostKeyChecking=no "$JUMP" "mkdir -p $DEST"
sshpass -p "$JUMP_PASS" scp -F /dev/null -o StrictHostKeyChecking=no \
  "$DIR/vps-services.html" "$DIR/vps-services.json" \
  "$DIR/scripts.html" "$DIR/scripts-manifest.json" \
  "$JUMP:$DEST/"

echo "Portal: http://192.168.199.189:8400/services/vps-services.html"
echo "Scripts: http://192.168.199.189:8400/services/scripts.html"
echo "Tip: python3 toolapi/ops/sync-portal.py  # full sync with script files"
