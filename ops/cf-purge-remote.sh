#!/bin/bash
set -euo pipefail
set -a
# shellcheck disable=SC1091
source "$HOME/.cloudflare.env"
set +a
python3 ~/toolapi/cloudflare_ai_rules.py || true
python3 ~/toolapi/ops/cf-purge-discovery.py
python3 ~/toolapi/ops/ping-indexnow.py
