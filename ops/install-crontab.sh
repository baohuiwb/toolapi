#!/bin/bash
# Install monitor + verify + inventory crontab on 189
set -euo pipefail
TOOLAPI="$HOME/toolapi"
OPS="$TOOLAPI/ops"
mkdir -p "$TOOLAPI"

add_line() {
  local tag="$1"
  local line="$2"
  (crontab -l 2>/dev/null | grep -vF "$tag" || true; echo "$line") | crontab -
}

add_line "monitor-all.sh" "*/5 * * * * bash $OPS/monitor-all.sh"
add_line "verify-v191.sh" "0 */6 * * * bash $OPS/verify-v191.sh >> $TOOLAPI/verify.log 2>&1"
add_line "collect-vps-inventory.sh" "*/30 * * * * bash $OPS/collect-vps-inventory.sh >> $TOOLAPI/inventory.log 2>&1"
add_line "verify-all.sh" "15 4 * * * bash $TOOLAPI/verify-all.sh >> $TOOLAPI/verify-all.log 2>&1"

echo "Crontab:"
crontab -l | grep -E 'toolapi|monitor|verify|inventory' || true
