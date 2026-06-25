#!/bin/bash
# Fix fail2ban on hash node (Python 3.8 + fail2ban 0.10.2). Run from 189 or locally.
set -euo pipefail
HASH=140.246.61.219
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
scp -F /dev/null -o StrictHostKeyChecking=no "$SCRIPT_DIR/fix-hash-fail2ban-remote.sh" "root@${HASH}:/tmp/"
ssh -F /dev/null -o StrictHostKeyChecking=no "root@${HASH}" \
  'chmod +x /tmp/fix-hash-fail2ban-remote.sh && MASTER_IP=180.157.120.33 bash /tmp/fix-hash-fail2ban-remote.sh'
