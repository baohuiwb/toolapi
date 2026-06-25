#!/bin/bash
# Cloudflare: cache rules for AI discovery + WAF skip for AI search bots
# Usage: source ~/.cloudflare.env && bash cloudflare-ai-rules.sh
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
exec python3 "${DIR}/cloudflare_ai_rules.py"
