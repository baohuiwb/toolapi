#!/bin/bash
# Backup analytics + API keys from hub — run daily on 189
set -euo pipefail
HUB="${HUB_IP:-140.246.38.7}"
BACKUP_DIR="${BACKUP_DIR:-$HOME/toolapi/backups}"
DATE="$(date +%Y%m%d)"
mkdir -p "$BACKUP_DIR"

ssh -F /dev/null -o StrictHostKeyChecking=no "root@${HUB}" \
  "tar czf - -C /opt/toolapi data 2>/dev/null || true" > "$BACKUP_DIR/data-${DATE}.tgz"

echo "Backup: $BACKUP_DIR/data-${DATE}.tgz ($(wc -c < "$BACKUP_DIR/data-${DATE}.tgz") bytes)"
