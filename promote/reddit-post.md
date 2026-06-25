# Reddit post — r/mcp / r/cursor

**Title:** ToolAPI — free public MCP server (81 tools, no API key, MCP Registry listed)

**Link:** https://toolapi.org/connect.html

---

If you're using Cursor or Claude with MCP, **ToolAPI** is a free option worth bookmarking:

- **81 tools** — cron, JSON Schema, semver, hash, regex, timezone, IP geo, etc.
- **18 workflows** — multi-step playbooks at `/workflows.json`
- **No API key** — SSE: `https://toolapi.org/sse`
- **AI discovery** — `for-ai.json`, `discover.json`, `ai.txt`
- **Status** — https://toolapi.org/status.html
- **Registry** — listed as `org.toolapi/hub` on the official MCP Registry
- **GitHub** — https://github.com/baohuiwb/toolapi

Cursor config:
```json
{"mcpServers":{"toolapi":{"url":"https://toolapi.org/sse"}}}
```

Permanently free (sponsor-supported). Feedback welcome on what tools to add next.
