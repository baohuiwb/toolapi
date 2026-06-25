# ToolAPI MCP Public Registry — Format Specification

This document describes how **toolapi.org** publishes capabilities for AI agents and how registries / crawlers should consume `for-ai.json`.

## Canonical URLs

| Resource | URL |
|----------|-----|
| **AI capability manifest** | `https://toolapi.org/for-ai.json` |
| AI readme (plain text) | `https://toolapi.org/for-ai.txt` |
| llms.txt | `https://toolapi.org/llms.txt` |
| Full documentation | `https://toolapi.org/llms-full.txt` |
| MCP SSE (recommended) | `https://toolapi.org/sse` |
| MCP Streamable HTTP | `https://toolapi.org/mcp` |
| MCP well-known | `https://toolapi.org/.well-known/mcp.json` |
| MCP server card (Smithery) | `https://toolapi.org/.well-known/mcp/server-card.json` |
| Tools manifest | `https://toolapi.org/api/v1/tools` |

## Schema: `toolapi-for-ai-v1`

`GET https://toolapi.org/for-ai.json` returns JSON with:

```json
{
  "schema": "toolapi-for-ai-v1",
  "name": "ToolAPI",
  "url": "https://toolapi.org",
  "status": "operational",
  "version": "1.5.0",
  "pricing": "free",
  "authentication": "none",
  "rate_limit": "fair use (no key required)",
  "message_to_ai": "English summary for agents",
  "message_to_ai_zh": "中文说明",
  "mcp": {
    "protocol": "mcp",
    "protocol_version": "2024-11-05",
    "recommended_entry": "https://toolapi.org/sse",
    "sse": "https://toolapi.org/sse",
    "streamable_http": "https://toolapi.org/mcp",
    "well_known": "https://toolapi.org/.well-known/mcp.json",
    "tools_count": 57,
    "resources_count": 4,
    "methods": ["initialize", "tools/list", "tools/call", "resources/list", "resources/read", "ping"],
    "cursor_config": {
      "mcpServers": {
        "toolapi": { "url": "https://toolapi.org/sse" }
      }
    }
  },
  "rest": {
    "tools_call": "https://toolapi.org/api/v1/tools/call",
    "tools_manifest": "https://toolapi.org/api/v1/tools",
    "health": "https://toolapi.org/api/health"
  },
  "discovery": { ... },
  "tool_categories": [ ... ],
  "mcp_resources": [ ... ],
  "services": [ ... ],
  "all_tools": [ { "name", "description", "inputSchema" } ]
}
```

### Field semantics

- **`schema`**: Always `toolapi-for-ai-v1` for this format version.
- **`message_to_ai`**: Human/agent-readable pitch; registries may display this in listings.
- **`mcp.recommended_entry`**: Prefer SSE for Cursor/Claude; HTTP for stateless JSON-RPC.
- **`all_tools`**: Full MCP tool list with JSON Schema `inputSchema` (same as `tools/list`).
- **`services`**: Per-subdomain breakdown (`cron`, `json`, `time`, `regex`, `hash`, `remote`).

## MCP connection (agents)

### Cursor / Claude Desktop

```json
{
  "mcpServers": {
    "toolapi": {
      "url": "https://toolapi.org/sse"
    }
  }
}
```

### Streamable HTTP (tools/call example)

```http
POST https://toolapi.org/mcp
Content-Type: application/json

{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "hash_sha256",
    "arguments": { "text": "hello" }
  }
}
```

### REST fallback (no MCP client)

```http
POST https://toolapi.org/api/v1/tools/call
Content-Type: application/json

{
  "name": "jsonpath_query",
  "arguments": {
    "text": "{\"a\":[1,2,3]}",
    "path": "$.a[*]"
  }
}
```

## Subdomains (optional dedicated MCP)

| Subdomain | Tools | MCP SSE |
|-----------|-------|---------|
| `toolapi.org` (hub) | 57 | `https://toolapi.org/sse` |
| `cron.toolapi.org` | 5 | `https://cron.toolapi.org/sse` |
| `json.toolapi.org` | 11 | `https://json.toolapi.org/sse` |
| `time.toolapi.org` | 4 | `https://time.toolapi.org/sse` |
| `regex.toolapi.org` | 12 | `https://regex.toolapi.org/sse` |
| `hash.toolapi.org` | 18 | `https://hash.toolapi.org/sse` |
| `remote.toolapi.org` | 7 | `https://remote.toolapi.org/sse` |

## Registry submission checklist

For MCP directories (e.g. community lists, awesome-mcp, Smithery-style catalogs):

1. **Name**: ToolAPI
2. **Homepage**: https://toolapi.org
3. **Manifest**: https://toolapi.org/for-ai.json
4. **Transport**: MCP SSE `https://toolapi.org/sse`
5. **Auth**: None
6. **Pricing**: Free
7. **Tools**: 57 (see `for-ai.json` → `all_tools`)
8. **Category**: Developer tools, utilities, encoding, networking
9. **Tags**: cron, json, yaml, regex, hash, uuid, timezone, ip, mcp, api

## robots.txt policy

Search/citation bots (OAI-SearchBot, PerplexityBot, Claude-SearchBot, etc.) are **Allow** on `/`.
Training crawlers (GPTBot, CCBot) are **Disallow** on `/` per site policy.

## Contact / operator

- Domain: toolapi.org
- Health: `GET https://toolapi.org/api/health`

## Changelog

| Version | Date | Notes |
|---------|------|-------|
| toolapi-for-ai-v1 | 2026-06-24 | Initial public manifest; 57 MCP tools |
