#!/bin/bash
set -euo pipefail
set -a
# shellcheck source=/dev/null
source "$HOME/.cloudflare.env"
set +a
python3 ~/toolapi/cloudflare_ai_rules.py
python3 ~/toolapi/ops/cf-purge-discovery.py
