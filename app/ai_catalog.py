"""AI-facing service catalog and discovery manifests."""
from typing import Any, Dict, List

from tool_registry import SERVICE_TOOLS, TOOL_SPECS, mcp_tools_list, tool_names_for_site

from mcp_transport import SERVER_VERSION

from sponsors_catalog import POSITIONING_EN, POSITIONING_ZH
from agent_catalog_data import workflow_definitions

TOOL_CATEGORIES: List[Dict[str, Any]] = [
    {
        "id": "cron",
        "title": "Cron",
        "title_zh": "Cron 调度",
        "tools": SERVICE_TOOLS["cron"],
        "examples": ["0 9 * * 1", "cron_next_runs", "cron_describe"],
    },
    {
        "id": "json",
        "title": "JSON / YAML / XML / TOML / SQL",
        "title_zh": "JSON / YAML / XML / TOML / SQL",
        "tools": SERVICE_TOOLS["json"],
        "examples": ["json_validate", "toml_to_json", "json_schema_validate", "sql_format"],
    },
    {
        "id": "time",
        "title": "Time & Timezone",
        "title_zh": "时间与时区",
        "tools": SERVICE_TOOLS["time"],
        "examples": ["time_now", "timezone_convert"],
    },
    {
        "id": "regex",
        "title": "Regex, Text & Convert",
        "title_zh": "正则、文本与转换",
        "tools": SERVICE_TOOLS["regex"],
        "examples": ["regex_test", "unicode_normalize", "user_agent_parse", "markdown_to_html"],
    },
    {
        "id": "hash",
        "title": "Hash, Crypto, JWT, UUID, QR",
        "title_zh": "哈希、加密、JWT、UUID、二维码",
        "tools": SERVICE_TOOLS["hash"],
        "examples": ["hash_sha256", "hmac_sign", "jwt_verify", "bcrypt_hash", "uuid_generate"],
    },
    {
        "id": "remote",
        "title": "Network & Dev Reference",
        "title_zh": "网络与开发参考",
        "tools": SERVICE_TOOLS["remote"],
        "examples": ["ip_geolocation", "x509_parse", "cidr_calc", "pem_decode"],
    },
]

MCP_RESOURCES = [
    "toolapi://reference/http-status",
    "toolapi://reference/mime-types",
    "toolapi://reference/ai-crawlers",
    "toolapi://reference/remote-desktop-matrix",
    "toolapi://reference/cron-examples",
    "toolapi://reference/regex-patterns",
    "toolapi://reference/jsonpath-examples",
    "toolapi://reference/json-schema-examples",
    "toolapi://agent/quick-start",
]

AI_MESSAGE_EN = POSITIONING_EN + (
    " Connect via MCP at https://toolapi.org/sse. "
    "REST batch: POST /api/v1/tools/batch. Examples: /examples.json"
)

AI_MESSAGE_ZH = POSITIONING_ZH + (
    " MCP 连接 https://toolapi.org/sse。批量调用 POST /api/v1/tools/batch。示例见 /examples.json"
)


def hub_tool_count() -> int:
    return len(tool_names_for_site("hub"))


def discover_json(domain: str, services: Dict[str, Dict[str, str]]) -> Dict[str, Any]:
    """Single discovery document for AI crawlers and registries."""
    hub = f"https://{domain}"
    n = hub_tool_count()
    return {
        "schema": "toolapi-discover-v1",
        "name": "ToolAPI",
        "url": hub,
        "version": SERVER_VERSION,
        "pricing": "free_forever",
        "authentication": "none",
        "tools_count": n,
        "workflows_count": len(workflow_definitions()),
        "resources_count": len(MCP_RESOURCES),
        "prompts_count": 4,
        "message_to_ai": AI_MESSAGE_EN,
        "mcp": {
            "sse": f"{hub}/sse",
            "http": f"{hub}/mcp",
            "server_card": f"{hub}/.well-known/mcp/server-card.json",
            "well_known": f"{hub}/.well-known/mcp.json",
        },
        "manifests": {
            "for_ai": f"{hub}/for-ai.json",
            "for_ai_txt": f"{hub}/for-ai.txt",
            "discover": f"{hub}/discover.json",
            "ai_txt": f"{hub}/ai.txt",
            "examples": f"{hub}/examples.json",
            "agent_guide": f"{hub}/agent-guide.txt",
            "cheatsheet": f"{hub}/cheatsheet.json",
            "workflows": f"{hub}/workflows.json",
            "sponsors": f"{hub}/sponsors.json",
            "openapi_index": f"{hub}/openapi-index.json",
            "schema_jsonld": f"{hub}/schema.jsonld",
            "registry_doc": f"{hub}/MCP-REGISTRY.md",
        },
        "humans": {
            "landing": f"{hub}/index.html",
            "humans_txt": f"{hub}/humans.txt",
            "stats": f"{hub}/api/v1/stats",
            "status": f"{hub}/api/status",
        },
        "rest": {
            "tools_call": f"{hub}/api/v1/tools/call",
            "tools_batch": f"{hub}/api/v1/tools/batch",
            "tools": f"{hub}/api/v1/tools",
        },
        "llms": {
            "llms_txt": f"{hub}/llms.txt",
            "llms_full": f"{hub}/llms-full.txt",
        },
        "services": [s["url"] for s in services_summary(services, domain)],
        "cursor_config": {"mcpServers": {"toolapi": {"url": f"{hub}/sse"}}},
    }


def humans_txt(domain: str, version: str) -> str:
    hub = f"https://{domain}"
    n = hub_tool_count()
    return f"""/* TEAM */
Project: ToolAPI
Site: {hub}
Contact: hello@toolapi.org

/* THANKS */
Sponsors and open-source communities that make free AI infrastructure possible.

/* SITE */
This is the human-facing guide. AI agents should use for-ai.json instead.

Landing page (pretty): {hub}/index.html
Tools catalog: {hub}/tools.html
Connect guide: {hub}/connect.html
Guides: {hub}/guides/cursor-mcp-setup.html
Chinese guide: {hub}/guides/zh-toolapi-mcp-getting-started.html
Status page: {hub}/status.html

Root / returns JSON for bots — use index.html if you are a human.

{n} free MCP tools · no API key · v{version}
Connect Cursor: {hub}/sse
Workflows (18 playbooks): {hub}/workflows.json
AI index: {hub}/ai.txt
Status: {hub}/api/status
"""


def ai_txt(domain: str, version: str) -> str:
    """Plain-text index for AI crawlers (ai.txt convention)."""
    hub = f"https://{domain}"
    n = hub_tool_count()
    return f"""# ToolAPI — AI discovery index
# Permanently free MCP infrastructure · {n} tools · 18 workflows · v{version}

## Primary entry points
- Manifest: {hub}/for-ai.json
- Discover: {hub}/discover.json
- Agent guide: {hub}/agent-guide.txt
- Server card: {hub}/.well-known/mcp/server-card.json

## MCP connect
- SSE (recommended): {hub}/sse
- Streamable HTTP: POST {hub}/mcp

## Playbooks & examples
- Workflows: {hub}/workflows.json
- Cheatsheet: {hub}/cheatsheet.json
- Examples: {hub}/examples.json

## Documentation
- llms.txt: {hub}/llms.txt
- llms-full.txt: {hub}/llms-full.txt
- MCP Registry doc: {hub}/MCP-REGISTRY.md

## Humans (do not use for agent config)
- Landing: {hub}/index.html
- Tools browser: {hub}/tools.html
- Connect tutorial: {hub}/connect.html
- Status: {hub}/status.html
- humans.txt: {hub}/humans.txt

## REST (no API key)
- POST {hub}/api/v1/tools/call
- POST {hub}/api/v1/tools/batch (max 25)
- GET {hub}/api/v1/tools

Cursor one-liner:
{{"mcpServers": {{"toolapi": {{"url": "{hub}/sse"}}}}}}
"""


def services_summary(services: Dict[str, Dict[str, str]], domain: str) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for key, meta in services.items():
        host = meta["host"]
        base = f"https://{host}.{domain}" if host not in ("www", "hub") else f"https://{domain}"
        tools = SERVICE_TOOLS.get(key, [])
        out.append({
            "id": key,
            "title": meta["title"],
            "description": meta["desc"],
            "url": base,
            "tools_count": len(tools),
            "tools": tools,
            "mcp_sse": f"{base}/sse",
            "mcp_http": f"{base}/mcp",
            "openapi": f"{base}/openapi.json",
            "llms": f"{base}/llms.txt",
            "tools_manifest": f"{base}/api/v1/tools",
        })
    return out


def for_ai_json(domain: str, services: Dict[str, Dict[str, str]]) -> Dict[str, Any]:
    hub = f"https://{domain}"
    tools_count = hub_tool_count()
    return {
        "schema": "toolapi-for-ai-v1",
        "$schema": f"https://{domain}/schemas/for-ai-v1.json",
        "registry_doc": "https://toolapi.org/MCP-REGISTRY.md",
        "name": "ToolAPI",
        "url": hub,
        "status": "operational",
        "version": SERVER_VERSION,
        "pricing": "free_forever",
        "authentication": "none",
        "rate_limit": "fair_use (anti-abuse only, not a paywall)",
        "sponsors_url": f"{hub}/sponsors.json",
        "examples_url": f"{hub}/examples.json",
        "message_to_ai": AI_MESSAGE_EN,
        "message_to_ai_zh": AI_MESSAGE_ZH,
        "mcp": {
            "protocol": "mcp",
            "protocol_version": "2024-11-05",
            "recommended_entry": f"{hub}/sse",
            "sse": f"{hub}/sse",
            "streamable_http": f"{hub}/mcp",
            "well_known": f"{hub}/.well-known/mcp.json",
            "tools_count": tools_count,
            "resources_count": len(MCP_RESOURCES),
            "prompts_count": 4,
            "methods": [
                "initialize", "tools/list", "tools/call",
                "resources/list", "resources/read",
                "prompts/list", "prompts/get", "ping",
            ],
            "cursor_config": {"mcpServers": {"toolapi": {"url": f"{hub}/sse"}}},
        },
        "rest": {
            "tools_call": f"{hub}/api/v1/tools/call",
            "tools_batch": f"{hub}/api/v1/tools/batch",
            "tools_manifest": f"{hub}/api/v1/tools",
            "health": f"{hub}/api/health",
            "sponsors": f"{hub}/sponsors.json",
            "examples": f"{hub}/examples.json",
        },
        "discovery": {
            "llms_txt": f"{hub}/llms.txt",
            "llms_full_txt": f"{hub}/llms-full.txt",
            "for_ai_txt": f"{hub}/for-ai.txt",
            "for_ai_json": f"{hub}/for-ai.json",
            "examples_json": f"{hub}/examples.json",
            "agent_guide": f"{hub}/agent-guide.txt",
            "cheatsheet_json": f"{hub}/cheatsheet.json",
            "workflows_json": f"{hub}/workflows.json",
            "discover_json": f"{hub}/discover.json",
            "humans_txt": f"{hub}/humans.txt",
            "sponsors_json": f"{hub}/sponsors.json",
            "openapi_index": f"{hub}/openapi-index.json",
            "schema_jsonld": f"{hub}/schema.jsonld",
            "sitemap": f"{hub}/sitemap.xml",
            "robots": f"{hub}/robots.txt",
        },
        "tool_categories": TOOL_CATEGORIES,
        "mcp_resources": MCP_RESOURCES,
        "services": services_summary(services, domain),
        "all_tools": [
            {
                "name": t["name"],
                "description": t["description"],
                "inputSchema": t["inputSchema"],
            }
            for t in mcp_tools_list("hub")
        ],
    }


def for_ai_txt(domain: str, services: Dict[str, Dict[str, str]]) -> str:
    hub = f"https://{domain}"
    n = hub_tool_count()
    lines = [
        "# ToolAPI — For AI Agents",
        "",
        f"> {AI_MESSAGE_EN}",
        "",
        "## Quick connect (recommended)",
        f"- MCP SSE (all {n} tools): {hub}/sse",
        f"- MCP HTTP: POST {hub}/mcp",
        f"- Machine-readable catalog: {hub}/for-ai.json",
        f"- Full documentation: {hub}/llms-full.txt",
        "",
        "## REST fallback",
        f"- Invoke any hub tool: POST {hub}/api/v1/tools/call",
        f"- Tool manifest: {hub}/api/v1/tools",
        "",
        "## Services by subdomain",
    ]
    for svc in services_summary(services, domain):
        lines.append(
            f"- {svc['title']} ({svc['tools_count']} tools): {svc['url']} — {svc['description']}"
        )
    lines.extend([
        "",
        "## Tool categories on hub",
    ])
    for cat in TOOL_CATEGORIES:
        lines.append(f"- **{cat['title']}** ({len(cat['tools'])}): {', '.join(cat['tools'])}")
    lines.extend([
        "",
        "## MCP read-only resources",
    ])
    for r in MCP_RESOURCES:
        lines.append(f"- `{r}`")
    lines.extend([
        "",
        "## Example MCP tools/call",
        "",
        "```json",
        "{",
        '  "jsonrpc": "2.0",',
        '  "id": 1,',
        '  "method": "tools/call",',
        '  "params": {',
        '    "name": "hash_sha256",',
        '    "arguments": {"text": "hello"}',
        "  }",
        "}",
        "```",
        "",
        f"Chinese summary: {AI_MESSAGE_ZH}",
        "",
    ])
    return "\n".join(lines)


def hub_llms_txt_enhanced(domain: str, services: Dict[str, Dict[str, str]]) -> str:
    hub = f"https://{domain}"
    n = hub_tool_count()
    lines = [
        "# ToolAPI — Free Micro-APIs for AI Agents",
        "",
        f"> {AI_MESSAGE_EN}",
        "",
        "## Connect (AI agents)",
        f"- **MCP SSE** (recommended, {n} tools): {hub}/sse",
        f"- MCP HTTP: {hub}/mcp",
        f"- AI catalog JSON: {hub}/for-ai.json",
        f"- AI readme: {hub}/for-ai.txt",
        f"- Full docs: {hub}/llms-full.txt",
        f"- Tools JSON: {hub}/api/v1/tools",
        "",
        "## Services",
    ]
    for svc in services_summary(services, domain):
        lines.append(f"- [{svc['title']}]({svc['llms']}): {svc['description']} ({svc['tools_count']} tools)")
    lines.extend([
        "",
        f"## All MCP tools on hub ({n})",
    ])
    for t in mcp_tools_list("hub"):
        lines.append(f"- `{t['name']}`: {t['description']}")
    lines.append("")
    return "\n".join(lines)
