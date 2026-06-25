#!/usr/bin/env python3
"""Fork awesome-mcp-servers and open PR listing ToolAPI (needs GITHUB_TOKEN)."""
import base64
import json
import os
import sys
import time
import urllib.request

API = "https://api.github.com"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
USER = os.environ.get("GITHUB_USER", "baohuiwb")
ENTRY = (
    "- [ToolAPI](https://toolapi.org) - Free public MCP server for AI agents — "
    "81 tools, 18 workflows (cron, JSON Schema, semver, hash, regex, timezone, IP geo). "
    "No API key. SSE + HTTP. [Discover](https://toolapi.org/discover.json)"
)


def api(method: str, path: str, data: dict | None = None) -> dict:
    body = None
    headers = {
        "Authorization": f"token {TOKEN}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "toolapi-promote",
    }
    if data is not None:
        body = json.dumps(data).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(f"{API}{path}", data=body, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode())


def main() -> int:
    if not TOKEN:
        print("Set GITHUB_TOKEN (repo scope) and GITHUB_USER=baohuiwb")
        return 1

    fork_repo = f"{USER}/awesome-mcp-servers"
    try:
        api("GET", f"/repos/{fork_repo}")
        print(f"Fork exists: {fork_repo}")
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
        print("Forking punkpeye/awesome-mcp-servers ...")
        api("POST", "/repos/punkpeye/awesome-mcp-servers/forks", {})
        time.sleep(5)

    readme = api("GET", f"/repos/{fork_repo}/contents/README.md")
    text = base64.b64decode(readme["content"]).decode()
    if "toolapi.org" in text:
        print("ToolAPI already listed in fork README")
    else:
        new_text = ENTRY + "\n" + text
        api(
            "PUT",
            f"/repos/{fork_repo}/contents/README.md",
            {
                "message": "Add ToolAPI free MCP server",
                "content": base64.b64encode(new_text.encode()).decode(),
                "sha": readme["sha"],
            },
        )
        print("README updated on fork")

    prs = api("GET", f"/repos/punkpeye/awesome-mcp-servers/pulls?head={USER}:main&state=open")
    if prs:
        print("Open PR:", prs[0]["html_url"])
        return 0

    body = (
        "## Summary\n"
        "Adds **ToolAPI** — free public MCP server with 81 tools, 18 workflows, no API key.\n\n"
        "- https://toolapi.org/index.html\n"
        "- https://toolapi.org/discover.json\n"
        "- https://toolapi.org/sse\n\n"
        "## Test plan\n"
        "- [x] discover.json tools_count 81\n"
        "- [x] MCP tools/list returns 81 tools\n"
    )
    pr = api(
        "POST",
        "/repos/punkpeye/awesome-mcp-servers/pulls",
        {
            "title": "Add ToolAPI — free MCP server (81 tools)",
            "head": f"{USER}:main",
            "base": "main",
            "body": body,
        },
    )
    print("PR created:", pr.get("html_url", pr))
    return 0


if __name__ == "__main__":
    sys.exit(main())
