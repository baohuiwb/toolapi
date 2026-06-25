## Summary

Adds **ToolAPI** — a free, public MCP server with **81 developer tools**, **18 workflows**, and **no API key**.

- Homepage: https://toolapi.org/index.html
- MCP SSE: https://toolapi.org/sse
- AI discover: https://toolapi.org/discover.json
- AI manifest: https://toolapi.org/for-ai.json
- Workflows: https://toolapi.org/workflows.json
- Smithery server card: https://toolapi.org/.well-known/mcp/server-card.json

Tools include cron, JSON/YAML/XML/JSONPath, JSON Schema, semver batch, timezone, regex, hash, UUID, QR, Markdown/HTML, IP geolocation, CIDR, and reference data. Also exposes 9 MCP resources and 4 prompts.

## Entry to add (suggested under *Developer Tools* or *Utilities*)

```markdown
- [ToolAPI](https://toolapi.org) [![smithery badge](https://smithery.ai/badge/toolapi)](https://smithery.ai/server/toolapi) - Free public MCP server for AI agents — 81 tools, 18 workflows (cron, JSON/YAML/XML, JSON Schema, semver, regex, hash, UUID, timezone, IP geo, CIDR, QR, Markdown/HTML). No API key. SSE + Streamable HTTP. Discover: /discover.json
```

(Remove Smithery badge line if not yet listed on Smithery.)

## Test plan

- [ ] `curl -s https://toolapi.org/discover.json` returns tools_count 81
- [ ] `curl -s https://toolapi.org/for-ai.json` returns 81 tools
- [ ] Connect via Cursor: `{"mcpServers":{"toolapi":{"url":"https://toolapi.org/sse"}}}`
- [ ] `tools/list` returns expected tool names
