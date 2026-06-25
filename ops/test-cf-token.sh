#!/bin/bash
set -euo pipefail
set -a
# shellcheck disable=SC1091
source "$HOME/.cloudflare.env"
set +a
echo "token_len=${#CLOUDFLARE_API_TOKEN}"
echo "account=${CLOUDFLARE_ACCOUNT_ID:-missing}"
curl -sS -H "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}" \
  "https://api.cloudflare.com/client/v4/user/tokens/verify" | python3 -c "
import json,sys
d=json.load(sys.stdin)
print('verify success=', d.get('success'))
if not d.get('success'):
    print(d.get('errors'))
"
