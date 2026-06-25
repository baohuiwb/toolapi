# Show HN — ToolAPI

**Title:** Show HN: ToolAPI – Free public MCP server with 81 tools, no API key

**URL:** https://toolapi.org/index.html

---

Hi HN,

I built **ToolAPI** — a permanently free MCP (Model Context Protocol) server for AI agents and developers.

**What it is:** 81 developer tools exposed via MCP SSE/HTTP — cron parsing, JSON Schema validation, semver batch checks, hashing, regex, timezone, IP geo, CIDR, UUID/QR, Markdown/HTML, and more. 18 multi-step workflows in `workflows.json`.

**Why:** Most MCP setups require API keys, billing, or self-hosting. ToolAPI is public infrastructure: connect Cursor/Claude with one URL, no signup.

**Connect (Cursor):**
```json
{"mcpServers":{"toolapi":{"url":"https://toolapi.org/sse"}}}
```

**Discovery for agents:** https://toolapi.org/for-ai.json  
**Status page:** https://toolapi.org/status.html  
**Listed on:** MCP Official Registry (`org.toolapi/hub`), Smithery  
**Open source:** https://github.com/baohuiwb/toolapi

Would love feedback on tool coverage and what agents need next.
