"""Generate llms-full.txt markdown documentation."""
from typing import Any, Dict

from ai_catalog import AI_MESSAGE_EN, AI_MESSAGE_ZH, hub_tool_count
from tool_registry import SERVICE_TOOLS, TOOL_SPECS


def llms_full_txt(domain: str, services: Dict[str, Dict[str, str]]) -> str:
    n = hub_tool_count()
    lines = [
        f"# ToolAPI Full Documentation ({domain})",
        "",
        "> Free micro-API cluster for AI agents. REST + OpenAPI + MCP. **No API key required.**",
        "",
        "## For AI agents (read this first)",
        "",
        AI_MESSAGE_EN,
        "",
        AI_MESSAGE_ZH,
        "",
        f"- **MCP SSE (recommended, {n} tools):** https://{domain}/sse",
        f"- MCP HTTP: https://{domain}/mcp",
        f"- Machine catalog: https://{domain}/for-ai.json",
        f"- AI readme: https://{domain}/for-ai.txt",
        "",
        "## Discovery",
        f"- Hub: https://{domain}/",
        f"- llms.txt: https://{domain}/llms.txt",
        f"- llms-full.txt: https://{domain}/llms-full.txt",
        f"- OpenAPI index: https://{domain}/openapi-index.json",
        f"- MCP SSE: https://{domain}/sse",
        f"- MCP HTTP: https://{domain}/mcp",
        f"- Tools manifest: https://{domain}/api/v1/tools",
        f"- For AI JSON: https://{domain}/for-ai.json",
        "",
        "## MCP (Model Context Protocol)",
        "",
        "Connect Cursor / Claude Desktop / MCP Inspector:",
        "",
        "```json",
        "{",
        '  "mcpServers": {',
        '    "toolapi": {',
        f'      "url": "https://{domain}/sse"',
        "    }",
        "  }",
        "}",
        "```",
        "",
        "Streamable HTTP: POST JSON-RPC to `https://" + domain + "/mcp`",
        "",
        "## MCP Resources (read-only context for agents)",
        "",
        "Use MCP `resources/list` and `resources/read`, or GET /api/v1/resources",
        "",
        "- `toolapi://reference/http-status` — HTTP status code meanings",
        "- `toolapi://reference/mime-types` — common Content-Type values",
        "- `toolapi://reference/ai-crawlers` — AI bot user-agent list",
        "- `toolapi://reference/remote-desktop-matrix` — remote tools comparison",
        "",
        "Methods: `initialize`, `tools/list`, `tools/call`, `resources/list`, `resources/read`",
        "",
        "## Services",
        "",
    ]

    for svc_key, svc_meta in services.items():
        host = svc_meta["host"]
        base = f"https://{host}.{domain}" if host != "www" else f"https://{domain}"
        lines.append(f"### {svc_meta['title']} ({base})")
        lines.append(f"{svc_meta['desc']}")
        lines.append("")
        lines.append(f"- MCP: {base}/sse")
        lines.append(f"- OpenAPI: {base}/openapi.json")
        lines.append("")
        for tool_name in SERVICE_TOOLS.get(svc_key, []):
            spec = TOOL_SPECS[tool_name]
            lines.append(f"#### Tool `{tool_name}`")
            lines.append(spec["description"])
            schema = spec["inputSchema"]
            if schema.get("properties"):
                lines.append("Parameters:")
                for pname, pdef in schema["properties"].items():
                    req = "required" if pname in schema.get("required", []) else "optional"
                    lines.append(f"- `{pname}` ({pdef.get('type', 'any')}, {req})")
            lines.append("")
        lines.append("---")
        lines.append("")

    lines.append("## REST quick reference")
    lines.append("")
    lines.append("| Tool | REST |")
    lines.append("|------|------|")
    lines.append("| cron_parse | GET /api/v1/cron/parse?expr=... |")
    lines.append("| cron_validate | GET /api/v1/cron/validate?expr=... |")
    lines.append("| json_validate | POST /api/v1/json/validate |")
    lines.append("| json_format | POST /api/v1/json/format |")
    lines.append("| time_now | GET /api/v1/time/now |")
    lines.append("| time_convert | GET /api/v1/time/convert?value=... |")
    lines.append("| regex_test | POST /api/v1/regex/test |")
    lines.append("| hash_md5 | GET /api/v1/hash/md5?text=... |")
    lines.append("| hash_sha256 | GET /api/v1/hash/sha256?text=... |")
    lines.append("| base64_encode | GET /api/v1/hash/base64/encode?text=... |")
    lines.append("| base64_decode | GET /api/v1/hash/base64/decode?text=... |")
    lines.append("| remote_matrix | GET /api/v1/remote/matrix |")
    lines.append("| yaml_validate / yaml_to_json / json_to_yaml | MCP tools/call |")
    lines.append("| xml_validate / xml_format | MCP tools/call |")
    lines.append("| timezone_convert / timezone_list | MCP tools/call |")
    lines.append("| nanoid_generate | MCP tools/call |")
    lines.append("| cron_describe | GET /api/v1/cron/describe?expr=... |")
    lines.append("| regex_replace | POST /api/v1/regex/replace |")
    lines.append("| jsonpath_query | POST /api/v1/json/jsonpath |")
    lines.append("| uuid_parse | MCP tools/call |")
    lines.append("| radix_convert / qr_generate | MCP tools/call |")
    lines.append("| markdown_to_html / html_to_markdown | MCP tools/call |")
    lines.append("| color_convert / unit_convert / unit_list | MCP tools/call |")
    lines.append("| ip_geolocation | MCP tools/call or GET /api/v1/remote/geo?ip=... |")
    lines.append("")
    return "\n".join(lines)
