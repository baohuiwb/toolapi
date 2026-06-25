# ToolAPI 推广清单

一键检查 + 各目录提交说明。

## 给人看的页面 vs 给 AI 的入口

| 受众 | URL | 说明 |
|------|-----|------|
| **人类** | https://toolapi.org/index.html | 落地页（配图、连接说明） |
| **人类** | https://toolapi.org/tools.html | 81 工具可搜索目录 |
| **人类** | https://toolapi.org/connect.html | Cursor/Claude 连接教程 |
| **人类** | https://toolapi.org/humans.txt | humans.txt 导航 |
| **AI** | https://toolapi.org/ | 根路径 JSON 发现（浏览器 Accept: html → index） |
| **AI** | https://toolapi.org/for-ai.json | 完整能力清单 |
| **AI** | https://toolapi.org/discover.json | 精简发现索引 |
| **AI** | https://toolapi.org/ai.txt | AI 爬虫纯文本索引 |
| **AI** | https://toolapi.org/agent-guide.txt | 代理指南 |

推广文案（英文，面向 AI 目录）：

```
ToolAPI — https://toolapi.org
Free MCP server for AI agents (81 tools, 18 workflows, no API key).

Discover:  https://toolapi.org/discover.json
AI index:  https://toolapi.org/ai.txt
Manifest:  https://toolapi.org/for-ai.json
MCP SSE:   https://toolapi.org/sse
Workflows: https://toolapi.org/workflows.json
Tools:     https://toolapi.org/tools.html
Connect:   https://toolapi.org/connect.html
Docs:      https://toolapi.org/MCP-REGISTRY.md
Humans:    https://toolapi.org/index.html

Cron, JSON/YAML/XML/JSONPath, JSON Schema, semver batch, timezone,
regex, hash, UUID, QR, Markdown/HTML, IP geolocation, CIDR, reference data.
```

## 1. 本地自检

```bash
bash promote/auto-promote.sh
```

## 2. Smithery（自动扫描 server-card）

1. 打开 https://smithery.ai/new
2. MCP URL：`https://toolapi.org/mcp`（或 SSE：`https://toolapi.org/sse`）
3. Smithery 会拉取 `/.well-known/mcp/server-card.json`（已部署在 hub）

## 3. 官方 MCP Registry

```bash
bash promote/publish-registry.sh
```

需域名验证 `toolapi.org` + `mcp-publisher`（`server.json` v1.9.2）：

```bash
npm install -g @modelcontextprotocol/mcp-publisher
mcp-publisher login   # 选择 DNS 验证 org.toolapi
mcp-publisher validate promote/server.json
mcp-publisher publish promote/server.json
```

`server.json` 命名空间：`org.toolapi/hub`（与 toolapi.org 域名绑定）。

## 4. PulseMCP

发邮件至 hello@pulsemcp.com，正文见 `promote/pulsemcp-email.txt`。

## 5. awesome-mcp-servers（GitHub PR）

Fork https://github.com/punkpeye/awesome-mcp-servers ，在 README 对应分类追加一行，PR 正文见 `promote/awesome-mcp-pr-body.md`。

## 6. 其他

- Cursor MCP 文档社区帖 / Discord
- Reddit r/mcp、r/cursor
- Hacker News Show HN（标题含 “Free MCP server, 81 tools, no API key”）
- 在博客/文档中链接 `discover.json` 与 `for-ai.json`

## 已完成的线上优化 (v1.9.2)

- `/tools.html`、`/connect.html`、3 篇 `/guides/*.html` — SEO 长尾页
- `/ai.txt` + IndexNow 部署后 ping
- server-card 含 4 MCP prompts
- 根路径 Accept 协商：浏览器 → index.html，AI → JSON
- `sitemap.xml` 含 lastmod + 子域 index.html
- `/.well-known/mcp/server-card.json`（Smithery / 爬虫）
- `/discover.json` — 单文件 AI 发现索引
- `/humans.txt` + `/index.html` — 人类入口分离
- Cloudflare：AI bot WAF 放行 + 发现路径缓存
- `for-ai.json`、`discover.json`、`llms.txt`、MCP 端点边缘缓存 1h
- `sitemap.xml`、`schema.jsonld`、`robots.txt` 指向全部发现端点
