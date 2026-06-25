#!/usr/bin/env python3
"""Verify CLOUDFLARE_API_TOKEN from cloudflare.local.env (no secret output)."""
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
token = kv.get("CLOUDFLARE_API_TOKEN", "")
req = urllib.request.Request(
    "https://api.cloudflare.com/client/v4/user/tokens/verify",
    headers={"Authorization": f"Bearer {token}"},
)
try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode())
except urllib.error.HTTPError as e:
    data = json.loads(e.read().decode())
print("success", data.get("success"))
if not data.get("success"):
    errs = data.get("errors") or data.get("messages") or data
    print("detail", errs)
