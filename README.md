# ToolAPI

Permanently free public MCP infrastructure for AI agents — **81 tools**, **18 workflows**, no API key.

- **Site:** https://toolapi.org
- **Connect:** https://toolapi.org/connect.html
- **AI discover:** https://toolapi.org/for-ai.json
- **MCP SSE:** https://toolapi.org/sse

```json
{"mcpServers": {"toolapi": {"url": "https://toolapi.org/sse"}}}
```

## What’s in this repo

- `app/` — FastAPI hub + MCP (REST + SSE + Streamable HTTP)
- `promote/` — Smithery / MCP Registry metadata
- `ops/` — health checks, CF purge, monitoring (no secrets in repo)

## Local deploy (operators only)

Secrets stay on your machine:

1. Copy `deploy.local.env.example` → `deploy.local.env`
2. Copy `cloudflare.env.example` → `~/.cloudflare.env` on your jump host
3. Run deploy scripts (they load `deploy.local.env` when present)

Do not commit `deploy.local.env`, `.env`, or Cloudflare tokens.

## Docs

- [TOOLAPI.md](TOOLAPI.md) — architecture and endpoints
- [promote/PROMOTE.md](promote/PROMOTE.md) — directory listings

## License

Public MCP service; infrastructure sponsored. See https://toolapi.org/sponsors.json
