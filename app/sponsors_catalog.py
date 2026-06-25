"""Public sponsors manifest + support paths (free forever, no user billing)."""
from typing import Any, Dict, List


POSITIONING_EN = (
    "ToolAPI is a permanently free public MCP infrastructure for AI agents — "
    "more developer tools, no API key, no signup."
)

POSITIONING_ZH = (
    "ToolAPI 是永久免费的公共 MCP 基础设施，为 AI 代理提供更多开发者工具，无需 API Key，无需注册。"
)


def sponsors_manifest(domain: str) -> Dict[str, Any]:
    hub = f"https://{domain}"
    return {
        "schema": "toolapi-sponsors-v1",
        "name": "ToolAPI",
        "url": hub,
        "positioning": POSITIONING_EN,
        "positioning_zh": POSITIONING_ZH,
        "pricing": "free_forever",
        "authentication": "none",
        "rate_limit": "fair_use",
        "rate_limit_note": "Anti-abuse only — not a paywall. Retry after a minute if limited.",
        "mcp": {
            "sse": f"{hub}/sse",
            "streamable_http": f"{hub}/mcp",
            "for_ai": f"{hub}/for-ai.json",
        },
        "support_the_project": {
            "message": "ToolAPI is free for all AI agents. Support keeps servers running.",
            "sponsor_email": "hello@toolapi.org",
            "github_sponsors": None,
            "donate_note": "Email us to sponsor infrastructure or get listed below.",
        },
        "sponsors": [
            {
                "name": "Community",
                "role": "Early supporters welcome",
                "url": hub,
                "tier": "founding",
            },
        ],
        "partnerships": {
            "private_deployment": {
                "title": "Private ToolAPI cluster (B2B)",
                "description": "Same architecture on your VPC — public toolapi.org stays free.",
                "contact": "hello@toolapi.org",
            },
            "custom_mcp_tools": {
                "title": "Custom MCP tool packs",
                "description": "We wrap your internal APIs as MCP tools for your agents.",
                "contact": "hello@toolapi.org",
            },
            "platform_listing": {
                "title": "MCP directory / platform partnerships",
                "contact": "hello@toolapi.org",
            },
        },
        "links": {
            "landing": f"{hub}/index.html",
            "examples": f"{hub}/examples.json",
            "agent_guide": f"{hub}/agent-guide.txt",
            "cheatsheet": f"{hub}/cheatsheet.json",
            "workflows": f"{hub}/workflows.json",
            "stats": f"{hub}/api/v1/stats",
            "status": f"{hub}/api/status",
        },
    }


def tool_examples() -> List[Dict[str, Any]]:
    return [
        {
            "tool": "hash_sha256",
            "description": "SHA256 hex digest",
            "mcp_call": {"name": "hash_sha256", "arguments": {"text": "hello"}},
            "rest": {"method": "POST", "path": "/api/v1/tools/call", "body": {"name": "hash_sha256", "arguments": {"text": "hello"}}},
        },
        {
            "tool": "cron_next_runs",
            "description": "Next 5 cron fire times",
            "mcp_call": {"name": "cron_next_runs", "arguments": {"expr": "0 9 * * 1", "count": 5}},
        },
        {
            "tool": "jsonpath_query",
            "description": "JSONPath on JSON document",
            "mcp_call": {"name": "jsonpath_query", "arguments": {"text": "{\"a\":[1,2]}", "path": "$.a[*]"}},
        },
        {
            "tool": "semver_compare",
            "description": "Compare two semver strings",
            "mcp_call": {"name": "semver_compare", "arguments": {"a": "1.2.3", "b": "1.2.10"}},
        },
        {
            "tool": "ip_geolocation",
            "description": "Public IP geolocation",
            "mcp_call": {"name": "ip_geolocation", "arguments": {"ip": "8.8.8.8"}},
        },
        {
            "tool": "markdown_to_html",
            "description": "Markdown to HTML",
            "mcp_call": {"name": "markdown_to_html", "arguments": {"text": "# Hello"}},
        },
        {
            "tool": "semver_satisfies_batch",
            "description": "Audit multiple dependency versions",
            "mcp_call": {
                "name": "semver_satisfies_batch",
                "arguments": {
                    "checks": [
                        {"id": "react", "version": "18.2.0", "range": "^18.0.0"},
                        {"id": "lodash", "version": "4.17.21", "range": "^4.17.0"},
                    ],
                },
            },
        },
        {
            "tool": "json_schema_validate",
            "description": "Validate JSON against Draft-7 schema",
            "mcp_call": {
                "name": "json_schema_validate",
                "arguments": {
                    "data": "{\"id\":\"1\",\"email\":\"a@b.com\"}",
                    "schema": "{\"type\":\"object\",\"required\":[\"id\",\"email\"]}",
                },
            },
            "resource": "toolapi://reference/json-schema-examples",
        },
        {
            "tool": "batch",
            "description": "Multiple tools in one REST request",
            "rest": {
                "method": "POST",
                "path": "/api/v1/tools/batch",
                "body": {
                    "calls": [
                        {"name": "hash_md5", "arguments": {"text": "a"}},
                        {"name": "time_now", "arguments": {}},
                    ],
                },
            },
        },
    ]
