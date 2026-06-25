#!/bin/bash
set -euo pipefail
scp -F /dev/null -o StrictHostKeyChecking=no ~/toolapi/ops/install-fail2ban.sh root@140.246.61.219:/tmp/
ssh -F /dev/null -o StrictHostKeyChecking=no root@140.246.61.219 \
  'chmod +x /tmp/install-fail2ban.sh && MASTER_IP=180.157.120.33 bash /tmp/install-fail2ban.sh'
