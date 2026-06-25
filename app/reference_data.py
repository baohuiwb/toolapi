"""Static reference data — MCP resources for AI agents (no external API)."""
import json
from typing import Any, Dict, List

HTTP_STATUS: Dict[int, str] = {
    200: "OK — request succeeded",
    201: "Created — resource created",
    204: "No Content — success with empty body",
    301: "Moved Permanently — redirect",
    302: "Found — temporary redirect",
    400: "Bad Request — invalid syntax or parameters",
    401: "Unauthorized — authentication required",
    403: "Forbidden — access denied",
    404: "Not Found — resource does not exist",
    405: "Method Not Allowed",
    408: "Request Timeout",
    409: "Conflict — state conflict",
    413: "Payload Too Large",
    429: "Too Many Requests — rate limited",
    500: "Internal Server Error",
    502: "Bad Gateway",
    503: "Service Unavailable",
    504: "Gateway Timeout",
}

MIME_TYPES: Dict[str, str] = {
    "application/json": "JSON data",
    "application/xml": "XML data",
    "application/pdf": "PDF document",
    "application/octet-stream": "Binary data",
    "text/html": "HTML document",
    "text/plain": "Plain text",
    "text/css": "CSS stylesheet",
    "text/javascript": "JavaScript",
    "image/png": "PNG image",
    "image/jpeg": "JPEG image",
    "image/gif": "GIF image",
    "image/svg+xml": "SVG image",
    "multipart/form-data": "HTML form upload",
}

AI_BOTS: List[Dict[str, str]] = [
    {"name": "OAI-SearchBot", "vendor": "OpenAI", "purpose": "Search citation"},
    {"name": "ChatGPT-User", "vendor": "OpenAI", "purpose": "ChatGPT browsing"},
    {"name": "GPTBot", "vendor": "OpenAI", "purpose": "Training (often blocked)"},
    {"name": "Claude-SearchBot", "vendor": "Anthropic", "purpose": "Search citation"},
    {"name": "ClaudeBot", "vendor": "Anthropic", "purpose": "Training"},
    {"name": "PerplexityBot", "vendor": "Perplexity", "purpose": "Search citation"},
    {"name": "Google-Extended", "vendor": "Google", "purpose": "AI training opt-in"},
]

CRON_EXAMPLES: List[Dict[str, str]] = [
    {"expr": "0 0 * * *", "meaning": "Daily at midnight"},
    {"expr": "0 9 * * 1", "meaning": "Every Monday 09:00"},
    {"expr": "*/15 * * * *", "meaning": "Every 15 minutes"},
    {"expr": "0 0 1 * *", "meaning": "First day of month midnight"},
    {"expr": "0 */6 * * *", "meaning": "Every 6 hours"},
]

REGEX_PATTERNS: Dict[str, str] = {
    "email": r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}",
    "url": r"https?://[^\s]+",
    "ipv4": r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
    "semver": r"\d+\.\d+\.\d+(?:-[\w.]+)?",
    "uuid": r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}",
    "cron": r"^(\S+\s+){4}\S+$",
}

JSONPATH_EXAMPLES: List[Dict[str, str]] = [
    {"path": "$.store.book[*].author", "description": "All book authors"},
    {"path": "$.items[0].id", "description": "First item id"},
    {"path": "$..price", "description": "All prices recursively"},
    {"path": "$.users[?(@.active==true)]", "description": "Filter active users"},
]

AGENT_QUICK_START = """# ToolAPI Quick Start for AI Agents

1. Connect MCP: https://toolapi.org/sse
2. tools/list — discover all tools
3. tools/call — invoke by name + arguments
4. resources/read toolapi://agent/quick-start — this guide
5. POST /api/v1/tools/batch — up to 25 calls in one request
6. GET /cheatsheet.json — task → tool mapping
7. GET /workflows.json — multi-step sequences

Free forever. Fair use 120 req/min/IP.
"""

MCP_RESOURCE_SPECS: List[Dict[str, str]] = [
    {
        "uri": "toolapi://reference/http-status",
        "name": "HTTP Status Codes",
        "description": "Common HTTP status codes with meanings for API debugging",
        "mimeType": "application/json",
    },
    {
        "uri": "toolapi://reference/mime-types",
        "name": "Common MIME Types",
        "description": "Frequently used MIME types for Content-Type headers",
        "mimeType": "application/json",
    },
    {
        "uri": "toolapi://reference/ai-crawlers",
        "name": "AI Crawler User-Agents",
        "description": "Known AI search and training bot identifiers",
        "mimeType": "application/json",
    },
    {
        "uri": "toolapi://reference/remote-desktop-matrix",
        "name": "Remote Desktop Tools Matrix",
        "description": "Structured comparison of remote desktop software",
        "mimeType": "application/json",
    },
    {
        "uri": "toolapi://reference/cron-examples",
        "name": "Cron Expression Examples",
        "description": "Common cron patterns with human meanings",
        "mimeType": "application/json",
    },
    {
        "uri": "toolapi://reference/regex-patterns",
        "name": "Common Regex Patterns",
        "description": "Ready-to-use regex for email, URL, IP, semver, UUID",
        "mimeType": "application/json",
    },
    {
        "uri": "toolapi://reference/jsonpath-examples",
        "name": "JSONPath Examples",
        "description": "Common JSONPath queries for agents",
        "mimeType": "application/json",
    },
    {
        "uri": "toolapi://reference/json-schema-examples",
        "name": "JSON Schema Examples",
        "description": "Sample Draft-7 schemas: user, api_error, paginated_list",
        "mimeType": "application/json",
    },
    {
        "uri": "toolapi://agent/quick-start",
        "name": "Agent Quick Start",
        "description": "Onboarding guide for AI agents using ToolAPI MCP",
        "mimeType": "text/markdown",
    },
]


def mcp_resources_list() -> List[Dict[str, str]]:
    return [
        {"uri": r["uri"], "name": r["name"], "description": r["description"], "mimeType": r["mimeType"]}
        for r in MCP_RESOURCE_SPECS
    ]


def mcp_resource_read(uri: str) -> Dict[str, Any]:
    if uri == "toolapi://reference/http-status":
        return {"uri": uri, "mimeType": "application/json", "text": json.dumps(HTTP_STATUS, indent=2)}
    if uri == "toolapi://reference/mime-types":
        return {"uri": uri, "mimeType": "application/json", "text": json.dumps(MIME_TYPES, indent=2)}
    if uri == "toolapi://reference/ai-crawlers":
        return {"uri": uri, "mimeType": "application/json", "text": json.dumps(AI_BOTS, indent=2)}
    if uri == "toolapi://reference/remote-desktop-matrix":
        from tool_registry import REMOTE_MATRIX
        return {"uri": uri, "mimeType": "application/json", "text": json.dumps(REMOTE_MATRIX, indent=2)}
    if uri == "toolapi://reference/cron-examples":
        return {"uri": uri, "mimeType": "application/json", "text": json.dumps(CRON_EXAMPLES, indent=2)}
    if uri == "toolapi://reference/regex-patterns":
        return {"uri": uri, "mimeType": "application/json", "text": json.dumps(REGEX_PATTERNS, indent=2)}
    if uri == "toolapi://reference/jsonpath-examples":
        return {"uri": uri, "mimeType": "application/json", "text": json.dumps(JSONPATH_EXAMPLES, indent=2)}
    if uri == "toolapi://reference/json-schema-examples":
        from json_schema_extra import EXAMPLE_SCHEMAS
        return {"uri": uri, "mimeType": "application/json", "text": json.dumps(EXAMPLE_SCHEMAS, indent=2)}
    if uri == "toolapi://agent/quick-start":
        return {"uri": uri, "mimeType": "text/markdown", "text": AGENT_QUICK_START}
    raise ValueError(f"Unknown resource: {uri}")
