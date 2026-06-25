"""MCP discovery artifacts for registries (Smithery, PulseMCP, etc.)."""
from typing import Any, Dict

from agent_catalog import mcp_prompts_list
from mcp_transport import SERVER_VERSION
from reference_data import mcp_resources_list
from tool_registry import mcp_tools_list


def mcp_server_card(site: str, domain: str) -> Dict[str, Any]:
    tools = mcp_tools_list(site)
    resources = mcp_resources_list()
    base = f"https://{domain}" if site == "hub" else f"https://{site}.{domain}"
    return {
        "serverInfo": {
            "name": "ToolAPI" if site == "hub" else f"ToolAPI-{site}",
            "version": SERVER_VERSION,
        },
        "authentication": {"required": False},
        "description": (
            "Free public MCP server for AI agents — 81 developer tools, 18 workflows, "
            "4 MCP prompts, no API key, free forever. Cron, JSON/YAML/XML/JSONPath, "
            "JSON Schema validation, semver batch, timezone, regex, hash, UUID, QR, "
            "Markdown/HTML, IP geolocation, CIDR, reference data."
        ),
        "links": {
            "homepage": base,
            "for_ai_manifest": f"https://{domain}/for-ai.json",
            "discover": f"https://{domain}/discover.json",
            "workflows": f"https://{domain}/workflows.json",
            "cheatsheet": f"https://{domain}/cheatsheet.json",
            "documentation": f"https://{domain}/MCP-REGISTRY.md",
            "llms_txt": f"https://{domain}/llms.txt",
            "ai_txt": f"https://{domain}/ai.txt",
        },
        "tools": [
            {
                "name": t["name"],
                "description": t["description"],
                "inputSchema": t["inputSchema"],
            }
            for t in tools
        ],
        "resources": [
            {
                "uri": r["uri"],
                "name": r.get("name", r["uri"]),
                "description": r.get("description", ""),
                "mimeType": r.get("mimeType", "text/plain"),
            }
            for r in resources
        ],
        "prompts": mcp_prompts_list(),
        "transports": {
            "sse": f"{base}/sse",
            "streamable_http": f"{base}/mcp",
        },
    }
