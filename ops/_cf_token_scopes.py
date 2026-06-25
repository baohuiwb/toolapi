#!/usr/bin/env python3
"""Show CF token verify metadata (no secret)."""
import json
import urllib.request
from pathlib import Path

p = Path(__file__).resolve().parents[1] / "cloudflare.local.env"
kv = {}
for line in p.read_text(encoding="utf-8-sig").splitlines():
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        kv[k.strip()] = v.strip()
token = kv["CLOUDFLARE_API_TOKEN"]
req = urllib.request.Request(
    "https://api.cloudflare.com/client/v4/user/tokens/verify",
    headers={"Authorization": f"Bearer {token}"},
)
with urllib.request.urlopen(req, timeout=30) as r:
    d = json.loads(r.read().decode())
print(json.dumps({k: d.get(k) for k in ("success", "messages", "errors")}, indent=2))
res = d.get("result") or {}
print("status", res.get("status"))
print("expires_on", res.get("expires_on"))
print("policies", json.dumps(res.get("policies"), indent=2)[:2000])
