#!/usr/bin/env python3
"""Ping IndexNow after deploy to notify search engines of new URLs."""
import json
import os
import sys
import urllib.request

DOMAIN = os.environ.get("DOMAIN", "toolapi.org")
INDEXNOW_KEY = os.environ.get("INDEXNOW_KEY", "toolapi-org-indexnow-key-v192")
HOST = f"https://{DOMAIN}"

URLS = [
    f"{HOST}/index.html",
    f"{HOST}/tools.html",
    f"{HOST}/connect.html",
    f"{HOST}/guides/cursor-mcp-setup.html",
    f"{HOST}/guides/json-schema-validation-mcp.html",
    f"{HOST}/guides/free-mcp-server-comparison.html",
    f"{HOST}/for-ai.json",
    f"{HOST}/discover.json",
    f"{HOST}/ai.txt",
]


def ping(endpoint: str) -> bool:
    body = json.dumps({"host": DOMAIN, "key": INDEXNOW_KEY, "urlList": URLS}).encode()
    req = urllib.request.Request(
        endpoint,
        data=body,
        method="POST",
        headers={"Content-Type": "application/json; charset=utf-8"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            print(f"{endpoint}: HTTP {resp.status}")
            return 200 <= resp.status < 300
    except Exception as e:
        print(f"{endpoint}: {e}")
        return False


def main() -> None:
    ok = ping("https://api.indexnow.org/indexnow")
    ping("https://www.bing.com/indexnow")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
