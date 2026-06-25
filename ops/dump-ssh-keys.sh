#!/bin/bash
set -euo pipefail
echo "=== wzm@189 jump key ==="
cat ~/.ssh/id_ed25519.pub
echo
echo "=== authorized_keys on jump (who can login wzm) ==="
cat ~/.ssh/authorized_keys 2>/dev/null || echo "(none)"
echo
echo "=== cloudflare.env ==="
if [[ -f ~/.cloudflare.env ]]; then
  grep -E '^CLOUDFLARE_(API_TOKEN|ACCOUNT_ID|ZONE_ID)=' ~/.cloudflare.env | sed 's/=.*/=***redacted***/'
else
  echo "MISSING"
fi
