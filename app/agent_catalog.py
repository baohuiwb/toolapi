"""AI agent discovery — guides, cheatsheets, workflows, MCP prompts."""
from typing import Any, Dict, List

from agent_catalog_data import cheatsheet_tasks, workflow_definitions


def agent_guide_txt(domain: str, tools_count: int) -> str:
    hub = f"https://{domain}"
    return f"""# ToolAPI Agent Guide

> Permanently free MCP infrastructure — {tools_count} tools, no API key.

## Connect

| Method | Endpoint |
|--------|----------|
| MCP SSE (recommended) | {hub}/sse |
| MCP HTTP | POST {hub}/mcp |
| REST single tool | POST {hub}/api/v1/tools/call |
| REST batch (≤25) | POST {hub}/api/v1/tools/batch |

## Discovery (read first)

1. {hub}/for-ai.json — full capability manifest
2. {hub}/agent-guide.txt — this file
3. {hub}/cheatsheet.json — task → tool mapping
4. {hub}/workflows.json — multi-step playbooks ({len(workflow_definitions())} workflows)
5. {hub}/examples.json — curl/MCP examples
6. {hub}/sponsors.json — support info (always free)

## Cursor

```json
{{"mcpServers": {{"toolapi": {{"url": "{hub}/sse"}}}}}}
```

## MCP resources

- toolapi://reference/http-status · mime-types · cron-examples
- toolapi://reference/regex-patterns · jsonpath-examples · json-schema-examples
- toolapi://agent/quick-start

## MCP prompts

`prompts/list` → debug-api-error · plan-cron-job · compare-versions

## High-value tools (v1.9)

- **json_schema_validate** — Draft-7 schema validation
- **semver_satisfies_batch** — audit many dependencies in one call
- **semver_satisfies** — single range check (^ ~ >=)

## Fair use

120 req/min/IP (anti-abuse). Retry after 60s if limited.

ToolAPI — free forever for AI agents.
"""


def cheatsheet_json(domain: str) -> Dict[str, Any]:
    return {
        "schema": "toolapi-cheatsheet-v2",
        "url": f"https://{domain}",
        "tasks": cheatsheet_tasks(domain),
    }


def workflows_json(domain: str) -> Dict[str, Any]:
    hub = f"https://{domain}"
    workflows = workflow_definitions()
    categories = sorted({w.get("category", "general") for w in workflows})
    return {
        "schema": "toolapi-workflows-v2",
        "description": "Multi-tool playbooks for AI agents",
        "count": len(workflows),
        "categories": categories,
        "workflows": workflows,
        "batch_endpoint": f"{hub}/api/v1/tools/batch",
        "batch_max": 25,
    }


MCP_PROMPTS: List[Dict[str, Any]] = [
    {
        "name": "debug-api-error",
        "description": "Analyze HTTP status + JSON error body",
        "arguments": [
            {"name": "status_code", "description": "HTTP status code", "required": True},
            {"name": "response_body", "description": "Response body text", "required": False},
        ],
    },
    {
        "name": "plan-cron-job",
        "description": "Validate and explain a cron schedule",
        "arguments": [
            {"name": "cron_expr", "description": "5-field cron expression", "required": True},
            {"name": "timezone", "description": "IANA timezone", "required": False},
        ],
    },
    {
        "name": "compare-versions",
        "description": "Compare semver versions or check range satisfaction",
        "arguments": [
            {"name": "version_a", "required": True},
            {"name": "version_b", "required": False},
            {"name": "range", "description": "npm range like ^1.0.0", "required": False},
        ],
    },
    {
        "name": "validate-json-schema",
        "description": "Validate JSON data against a JSON Schema",
        "arguments": [
            {"name": "data", "description": "JSON document text", "required": True},
            {"name": "schema", "description": "JSON Schema text", "required": True},
        ],
    },
]


def mcp_prompts_list() -> List[Dict[str, Any]]:
    return [
        {"name": p["name"], "description": p["description"], "arguments": p["arguments"]}
        for p in MCP_PROMPTS
    ]


def mcp_prompt_get(name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
    if name == "debug-api-error":
        code = int(arguments.get("status_code", 0))
        body = arguments.get("response_body", "")
        return {
            "description": "Debug API error",
            "messages": [{
                "role": "user",
                "content": {
                    "type": "text",
                    "text": (
                        f"HTTP {code}. Body: {str(body)[:500]}\n"
                        "Use http_status_lookup, json_validate, jsonpath_query."
                    ),
                },
            }],
            "suggested_tools": ["http_status_lookup", "json_validate", "jsonpath_query"],
        }
    if name == "plan-cron-job":
        expr = arguments.get("cron_expr", "")
        tz = arguments.get("timezone", "UTC")
        return {
            "description": "Plan cron job",
            "messages": [{
                "role": "user",
                "content": {
                    "type": "text",
                    "text": f"Cron `{expr}` tz={tz}. Use cron_validate → describe → next_runs.",
                },
            }],
            "suggested_tools": [
                "cron_validate", "cron_semantic_validate", "cron_describe", "cron_next_runs",
            ],
        }
    if name == "compare-versions":
        a = arguments.get("version_a", "")
        b = arguments.get("version_b", "")
        rng = arguments.get("range", "")
        tools = ["semver_parse", "semver_compare", "semver_satisfies", "semver_satisfies_batch"]
        return {
            "description": "Compare semver",
            "messages": [{
                "role": "user",
                "content": {
                    "type": "text",
                    "text": f"Versions: {a} vs {b or rng}. Use semver tools; batch for many deps.",
                },
            }],
            "suggested_tools": tools,
        }
    if name == "validate-json-schema":
        return {
            "description": "JSON Schema validation",
            "messages": [{
                "role": "user",
                "content": {
                    "type": "text",
                    "text": "Validate JSON with json_schema_validate. See resource json-schema-examples.",
                },
            }],
            "suggested_tools": ["json_validate", "json_schema_validate"],
            "suggested_resources": ["toolapi://reference/json-schema-examples"],
        }
    raise ValueError(f"Unknown prompt: {name}")
