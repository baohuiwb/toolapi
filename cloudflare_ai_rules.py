#!/usr/bin/env python3
"""Apply Cloudflare cache + AI bot allow rules for toolapi.org."""
import json
import os
import sys
import urllib.error
import urllib.request

API = "https://api.cloudflare.com/client/v4"


def env(name: str) -> str:
    v = os.environ.get(name, "").strip()
    if not v:
        print(f"Missing env: {name}")
        sys.exit(1)
    return v


def cf_request(token: str, method: str, path: str, body: dict | None = None) -> dict:
    url = f"{API}{path}"
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            raise urllib.error.HTTPError(e.url, e.code, raw, e.headers, None) from e


def merge_rules(existing: dict, description: str, new_rule: dict) -> list:
    rules = []
    if existing.get("success") and existing.get("result"):
        rules = list(existing["result"].get("rules") or [])
    rules = [r for r in rules if r.get("description") != description]
    rules.insert(0, new_rule)
    return rules


def main() -> None:
    token = env("CLOUDFLARE_API_TOKEN")
    domain = os.environ.get("DOMAIN", "toolapi.org")

    verify = cf_request(token, "GET", "/user/tokens/verify")
    if verify.get("success"):
        print("Token OK (verify)")
    else:
        print("verify:", verify.get("errors"), "— checking zone API...")
        probe = cf_request(token, "GET", f"/zones?name={domain}")
        if not probe.get("success"):
            print("Token cannot access zones:", probe)
            sys.exit(1)
        print("Token OK (zone access)")

    zones = cf_request(token, "GET", f"/zones?name={domain}")
    zone_id = os.environ.get("CLOUDFLARE_ZONE_ID", "").strip()
    if not zone_id:
        if not zones.get("result"):
            print("Zone not found:", zones)
            print("Set CLOUDFLARE_ZONE_ID in ~/.cloudflare.env if token lacks Zone:Read")
            sys.exit(1)
        zone_id = zones["result"][0]["id"]
    print(f"ZONE_ID={zone_id}")

    cache_expr = (
        "(http.request.uri.path eq \"/for-ai.json\" or "
        "http.request.uri.path eq \"/for-ai.txt\" or "
        "http.request.uri.path eq \"/examples.json\" or "
        "http.request.uri.path eq \"/agent-guide.txt\" or "
        "http.request.uri.path eq \"/cheatsheet.json\" or "
        "http.request.uri.path eq \"/workflows.json\" or "
        "http.request.uri.path eq \"/discover.json\" or "
        "http.request.uri.path eq \"/humans.txt\" or "
        "http.request.uri.path eq \"/ai.txt\" or "
        "http.request.uri.path eq \"/index.html\" or "
        "http.request.uri.path eq \"/tools.html\" or "
        "http.request.uri.path eq \"/connect.html\" or "
        "http.request.uri.path eq \"/guides/cursor-mcp-setup.html\" or "
        "http.request.uri.path eq \"/guides/json-schema-validation-mcp.html\" or "
        "http.request.uri.path eq \"/guides/free-mcp-server-comparison.html\" or "
        "http.request.uri.path eq \"/sponsors.json\" or "
        "http.request.uri.path eq \"/pricing.json\" or "
        "http.request.uri.path eq \"/llms.txt\" or "
        "http.request.uri.path eq \"/llms-full.txt\" or "
        "http.request.uri.path eq \"/openapi-index.json\" or "
        "http.request.uri.path eq \"/schema.jsonld\" or "
        "http.request.uri.path eq \"/sitemap.xml\" or "
        "http.request.uri.path eq \"/robots.txt\" or "
        "http.request.uri.path eq \"/.well-known/mcp.json\" or "
        "http.request.uri.path eq \"/.well-known/mcp/server-card.json\" or "
        "http.request.uri.path eq \"/api/v1/tools\")"
    )

    cache_rule = {
        "description": "ToolAPI: cache AI discovery endpoints (1h edge)",
        "expression": cache_expr,
        "action": "set_cache_settings",
        "enabled": True,
        "action_parameters": {
            "cache": True,
            "edge_ttl": {"mode": "override_origin", "default": 3600},
            "browser_ttl": {"mode": "override_origin", "default": 3600},
        },
    }

    print("=== Cache rules ===")
    try:
        existing_cache = cf_request(
            token, "GET", f"/zones/{zone_id}/rulesets/phases/http_request_cache_settings/entrypoint"
        )
    except urllib.error.HTTPError as e:
        existing_cache = {"success": False, "result": {"rules": []}}
        print("No existing cache entrypoint:", e.code)

    cache_rules = merge_rules(existing_cache, cache_rule["description"], cache_rule)
    cache_resp = cf_request(
        token,
        "PUT",
        f"/zones/{zone_id}/rulesets/phases/http_request_cache_settings/entrypoint",
        {"rules": cache_rules},
    )
    print("cache success:", cache_resp.get("success"), "errors:", cache_resp.get("errors"))

    bot_expr = (
        "(http.user_agent contains \"OAI-SearchBot\" or "
        "http.user_agent contains \"ChatGPT-User\" or "
        "http.user_agent contains \"PerplexityBot\" or "
        "http.user_agent contains \"Perplexity-User\" or "
        "http.user_agent contains \"Claude-SearchBot\" or "
        "http.user_agent contains \"Claude-Web\" or "
        "http.user_agent contains \"ClaudeBot\" or "
        "http.user_agent contains \"GPTBot\" or "
        "http.user_agent contains \"Google-Extended\" or "
        "http.user_agent contains \"Applebot-Extended\" or "
        "http.user_agent contains \"Bytespider\" or "
        "http.user_agent contains \"CCBot\" or "
        "http.user_agent contains \"anthropic-ai\" or "
        "http.user_agent contains \"Amazonbot\" or "
        "http.user_agent contains \"meta-externalagent\" or "
        "http.user_agent contains \"Cursor\" or "
        "http.user_agent contains \"SmitheryBot\" or "
        "http.user_agent contains \"ToolAPI\" or "
        "http.user_agent contains \"modelcontextprotocol\")"
    )

    waf_rule = {
        "description": "ToolAPI: allow AI search and MCP agents",
        "expression": bot_expr,
        "action": "skip",
        "enabled": True,
        "action_parameters": {
            "ruleset": "current",
            "phases": [
                "http_request_sbfm",
                "http_request_firewall_managed",
            ],
        },
    }

    print("=== WAF skip (AI bots) ===")
    try:
        existing_waf = cf_request(
            token, "GET", f"/zones/{zone_id}/rulesets/phases/http_request_firewall_custom/entrypoint"
        )
    except urllib.error.HTTPError:
        existing_waf = {"success": False, "result": {"rules": []}}

    waf_rules = merge_rules(existing_waf, waf_rule["description"], waf_rule)
    waf_resp = cf_request(
        token,
        "PUT",
        f"/zones/{zone_id}/rulesets/phases/http_request_firewall_custom/entrypoint",
        {"rules": waf_rules},
    )
    print("waf success:", waf_resp.get("success"), "errors:", waf_resp.get("errors"))

    # Lower security level on discovery paths (helps if Bot Fight still blocks)
    disc_expr = (
        "(http.request.uri.path eq \"/for-ai.json\" or "
        "http.request.uri.path eq \"/for-ai.txt\" or "
        "http.request.uri.path eq \"/pricing.json\" or "
        "http.request.uri.path eq \"/llms.txt\" or "
        "http.request.uri.path eq \"/api/health\" or "
        "http.request.uri.path eq \"/api/status\" or "
        "http.request.uri.path eq \"/.well-known/mcp/server-card.json\" or "
        "http.request.uri.path eq \"/mcp\" or "
        "http.request.uri.path eq \"/sse\")"
    )
    cfg_rule = {
        "description": "ToolAPI: low security for AI discovery paths",
        "expression": disc_expr,
        "action": "set_config",
        "enabled": True,
        "action_parameters": {"security_level": "essentially_off"},
    }

    print("=== Config (discovery security level) ===")
    try:
        existing_cfg = cf_request(
            token, "GET", f"/zones/{zone_id}/rulesets/phases/http_config_settings/entrypoint"
        )
    except urllib.error.HTTPError:
        existing_cfg = {"success": False, "result": {"rules": []}}

    cfg_rules = merge_rules(existing_cfg, cfg_rule["description"], cfg_rule)
    cfg_resp = cf_request(
        token,
        "PUT",
        f"/zones/{zone_id}/rulesets/phases/http_config_settings/entrypoint",
        {"rules": cfg_rules},
    )
    print("config success:", cfg_resp.get("success"), "errors:", cfg_resp.get("errors"))

    print("Done. Test: curl -sI https://toolapi.org/for-ai.json")


if __name__ == "__main__":
    main()
