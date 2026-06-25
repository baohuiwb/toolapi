#!/usr/bin/env python3
"""List zones visible to token (no secret output)."""
import json
import urllib.request
from pathlib import Path

p = Path(__file__).resolve().parents[1] / "cloudflare.local.env"
kv: dict[str, str] = {}
for line in p.read_text(encoding="utf-8-sig").splitlines():
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        kv[k.strip()] = v.strip()
token = kv["CLOUDFLARE_API_TOKEN"]
account = kv.get("CLOUDFLARE_ACCOUNT_ID", "")

def get(path: str) -> dict:
    req = urllib.request.Request(
        f"https://api.cloudflare.com/client/v4{path}",
        headers={"Authorization": f"Bearer {token}"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())

for name in ("toolapi.org", ""):
    q = f"/zones?name={name}" if name else "/zones?per_page=50"
    d = get(q)
    print("query", repr(name or "all"), "count", d.get("result_info", {}).get("count", len(d.get("result", []))))
    for z in d.get("result", [])[:10]:
        print(" ", z.get("name"), z.get("id"), z.get("status"))

if account:
    d2 = get(f"/accounts/{account}/tokens/verify")
    print("account_verify", d2.get("success"))
