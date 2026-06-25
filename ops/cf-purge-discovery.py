#!/usr/bin/env python3
"""Purge Cloudflare cache for ToolAPI discovery URLs."""
import json
import os
import sys
import urllib.error
import urllib.request

API = "https://api.cloudflare.com/client/v4"
DOMAIN = os.environ.get("DOMAIN", "toolapi.org")
PATHS = [
    "/for-ai.json", "/for-ai.txt", "/discover.json", "/humans.txt", "/ai.txt",
    "/workflows.json", "/cheatsheet.json", "/agent-guide.txt",
    "/examples.json", "/sponsors.json", "/llms.txt", "/llms-full.txt",
    "/index.html", "/tools.html", "/connect.html",
    "/guides/cursor-mcp-setup.html", "/guides/json-schema-validation-mcp.html",
    "/guides/free-mcp-server-comparison.html",
    "/openapi-index.json", "/schema.jsonld", "/sitemap.xml",
    "/.well-known/mcp/server-card.json", "/.well-known/mcp.json",
    "/.well-known/indexnow-key.txt",
]


def main() -> None:
    token = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
    if not token:
        print("Missing CLOUDFLARE_API_TOKEN")
        sys.exit(1)

    zone_id = os.environ.get("CLOUDFLARE_ZONE_ID", "").strip()
    if not zone_id:
        zones = json.loads(
            urllib.request.urlopen(
                urllib.request.Request(
                    f"{API}/zones?name={DOMAIN}",
                    headers={"Authorization": f"Bearer {token}"},
                ),
                timeout=60,
            ).read().decode()
        )
        if not zones.get("result"):
            print("Zone not found — set CLOUDFLARE_ZONE_ID in ~/.cloudflare.env")
            print("(Zone ID for toolapi.org: 7f2bbd3047ba5c7d93813213711a0c24)")
            sys.exit(1)
        zone_id = zones["result"][0]["id"]
    print(f"ZONE_ID={zone_id}")
    prefixes = [f"{DOMAIN}{p}" for p in PATHS]
    prefixes += [f"www.{DOMAIN}{p}" for p in PATHS[:3]]

    body = json.dumps({"prefixes": prefixes}).encode()
    req = urllib.request.Request(
        f"{API}/zones/{zone_id}/purge_cache",
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
    )
    try:
        resp = json.loads(urllib.request.urlopen(req, timeout=90).read().decode())
        print("purge success:", resp.get("success"), "errors:", resp.get("errors"))
        if not resp.get("success"):
            sys.exit(1)
    except urllib.error.HTTPError as e:
        print("purge failed:", e.read().decode())
        sys.exit(1)


if __name__ == "__main__":
    main()
