#!/bin/bash
# Collect live service state from 7 VPS via SSH (run on 189)
set -uo pipefail
OUT="${OUT:-$HOME/vps-manager/www/services/vps-live.json}"
mkdir -p "$(dirname "$OUT")"
TS="$(date -Iseconds)"
TMP="$(mktemp)"

VPS=(
  "hub:140.246.38.7:toolapi-hub"
  "cron:101.91.166.23:toolapi-cron"
  "json:101.91.211.160:toolapi-json"
  "remote:203.33.214.114:toolapi-remote"
  "time:140.246.12.16:toolapi-time"
  "hash:140.246.61.219:toolapi-hash"
  "regex:101.91.161.1:toolapi-regex"
)

for spec in "${VPS[@]}"; do
  IFS=: read -r site ip svc <<< "$spec"
  echo "=== $site ===" >> "$TMP"
  ssh -F /dev/null -o StrictHostKeyChecking=no -o ConnectTimeout=12 "root@${ip}" bash -s "$svc" <<'REMOTE' >> "$TMP" || echo "SSH_FAIL" >> "$TMP"
svc="$1"
echo "toolapi=$(systemctl is-active "$svc" 2>/dev/null || echo unknown)"
echo "cloudflared=$(systemctl is-active cloudflared 2>/dev/null || echo unknown)"
echo "fail2ban=$(systemctl is-active fail2ban 2>/dev/null || echo unknown)"
echo "beszel=$(systemctl is-active beszel-agent 2>/dev/null || echo unknown)"
curl -s --max-time 3 http://127.0.0.1:8080/api/health || echo HEALTH_FAIL
echo
curl -s --max-time 3 http://127.0.0.1:8080/api/v1/stats || echo STATS_FAIL
echo
cat /opt/toolapi/data/call_log.json 2>/dev/null || echo CALLLOG_FAIL
echo
df -h / | tail -1
REMOTE
done

PUB=$(curl -s --max-time 20 https://toolapi.org/api/status || echo "{}")

python3 - "$TMP" "$OUT" "$TS" "$PUB" <<'PY'
import json, sys, re
tmp, out, ts, pub = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
text = open(tmp, encoding="utf-8").read()
servers = []
for block in re.split(r"=== (\w+) ===", text):
    pass
# parse blocks
parts = re.split(r"=== (\w+) ===\n", text)
it = iter(parts)
if parts and not parts[0].strip():
    next(it)
for site in it:
    body = next(it, "")
    entry = {"id": site, "lines": body.strip()}
    for ln in body.splitlines():
        if ln.startswith("toolapi="):
            entry["toolapi"] = ln.split("=", 1)[1]
        elif ln.startswith("cloudflared="):
            entry["cloudflared"] = ln.split("=", 1)[1]
        elif ln.startswith("fail2ban="):
            entry["fail2ban"] = ln.split("=", 1)[1]
        elif ln.startswith("beszel="):
            entry["beszel"] = ln.split("=", 1)[1]
        elif ln.strip().startswith("{") and "version" in ln and "calls_today" not in ln:
            try:
                entry["health"] = json.loads(ln)
            except json.JSONDecodeError:
                pass
        elif ln.strip().startswith("{") and "calls_today" in ln:
            try:
                entry["stats"] = json.loads(ln)
            except json.JSONDecodeError:
                pass
        elif ln.strip().startswith("{") and '"entries"' in ln:
            try:
                entry["call_log"] = json.loads(ln)
            except json.JSONDecodeError:
                pass
        elif "%" in ln and "/" in ln:
            entry["disk"] = ln.strip()
    if "SSH_FAIL" in body:
        entry["ssh"] = "fail"
    servers.append(entry)
try:
    status = json.loads(pub)
except json.JSONDecodeError:
    status = {"raw": pub[:300]}

cluster_calls_today = 0
cluster_total = 0
stats_day = ""
cluster_log = []
for entry in servers:
    st = entry.get("stats") or {}
    if isinstance(st, dict) and st.get("day"):
        stats_day = st.get("day", stats_day)
        cluster_calls_today += int(st.get("calls_today") or 0)
        cluster_total += int(st.get("total_calls") or 0)
    clog = entry.get("call_log") or {}
    if isinstance(clog, dict):
        for row in clog.get("entries") or []:
            if isinstance(row, dict):
                cluster_log.append({**row, "node": entry.get("id", "?")})
cluster_log.sort(key=lambda r: r.get("ts") or 0, reverse=True)
cluster_log = cluster_log[:150]

doc = {
    "lastCollected": ts,
    "publicStatus": status,
    "clusterStats": {
        "day": stats_day,
        "calls_today_success": cluster_calls_today,
        "total_calls_success": cluster_total,
        "nodes_reporting": sum(1 for e in servers if e.get("stats")),
        "log_entries": len(cluster_log),
    },
    "clusterCallLog": cluster_log,
    "servers": servers,
}
json.dump(doc, open(out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print("OK", out, len(servers))
PY

rm -f "$TMP"
