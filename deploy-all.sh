#!/bin/bash
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
for spec in "hub:www" "cron:cron" "json:json" "remote:remote" "time:time" "hash:hash" "regex:regex"; do
  SITE="${spec%%:*}"
  SUB="${spec##*:}"
  SITE="$SITE" HOSTNAME_SUB="$SUB" bash "$DIR/deploy-one.sh"
  sleep 2
done
echo "All 7 services deployed. Configure Cloudflare Tunnels next."
