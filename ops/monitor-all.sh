#!/bin/bash
# Cluster health — run from 189 (crontab every 5 min)
set -euo pipefail
LOG="${LOG:-$HOME/toolapi/monitor.log}"
ALERT="${LOG}.alert"
TS="$(date '+%Y-%m-%d %H:%M:%S')"
UA="ToolAPI-Monitor/1.9"

check_url() {
  local url="$1"
  local label="$2"
  local expect="${3:-200}"
  local code
  code=$(curl -s -o /dev/null -w "%{http_code}" --max-time 15 -A "$UA" "$url" || echo "000")
  echo "$TS $label $code"
  if [[ "$code" != "$expect" ]]; then
    echo "$TS ALERT $label $code" >> "$ALERT"
  fi
}

rotate_alert() {
  if [[ -f "$ALERT" ]] && [[ $(wc -l < "$ALERT") -gt 50 ]]; then
    tail -50 "$ALERT" > "${ALERT}.tmp" && mv "${ALERT}.tmp" "$ALERT"
  fi
}

{
  echo "=== $TS ==="
  check_url "https://toolapi.org/api/health" hub.health
  check_url "https://toolapi.org/for-ai.json" for-ai
  check_url "https://toolapi.org/discover.json" discover
  check_url "https://toolapi.org/workflows.json" workflows
  check_url "https://toolapi.org/index.html" index.html
  check_url "https://toolapi.org/pricing.json" pricing 302
  check_url "https://toolapi.org/api/v1/stats" stats
  curl -s --max-time 20 -A "$UA" "https://toolapi.org/api/status" | head -c 200
  echo
  for sub in cron json time regex hash remote; do
    check_url "https://${sub}.toolapi.org/api/health" "${sub}.health"
  done
} >> "$LOG"

rotate_alert
