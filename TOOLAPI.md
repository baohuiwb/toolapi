# toolapi.org 项目说明

> 微 API 集群：7 台 VPS + 1 个主域 + Cloudflare Tunnel，面向 AI 发现、REST 调用与 **MCP 直连**。  
> 最后更新：2026-06-25（MCP **v1.9.1** · **81** 工具 · manifest 缓存 · 6/6 健康）

---

## 0. 工作进展摘要

| 阶段 | 状态 | 内容 |
|------|------|------|
| 基础设施 | ✅ | 7 VPS + CF Tunnel + 公网 HTTPS |
| MCP 真协议 | ✅ | SSE + Streamable HTTP + **prompts** |
| 工具 | ✅ | **81** 个 MCP 工具 + **9** 个只读资源 + **4** prompts |
| **永久免费** | ✅ | 无 API Key、`sponsors.json`、120 rpm 防滥用 |
| AI 发现 | ✅ | `for-ai.json`、`discover.json`、`humans.txt`、`index.html`、18 workflows |
| 安全 | ✅ | fail2ban 7/7 · SSH 密钥脚本 · Beszel 45876 收口 |
| 运营 | ✅ | stats、status、batch(25)、监控 crontab |
| 7 台同步 | ✅ | **v1.9.1** · 6/6 子域健康 |
| 运维自动化 | ✅ | 189 crontab：monitor / verify / inventory |

**当前版本**：`1.9.1`

**给 AI 的一行宣告**：

```
ToolAPI https://toolapi.org — 81 free MCP tools, no API key.
Manifest: https://toolapi.org/for-ai.json · Discover: https://toolapi.org/discover.json · MCP: https://toolapi.org/sse
Humans: https://toolapi.org/index.html
```

## 0.1 给人看的页面 vs 给 AI 的入口

| 受众 | URL |
|------|-----|
| 人类 | https://toolapi.org/index.html |
| 人类 | https://toolapi.org/humans.txt |
| AI | https://toolapi.org/ （JSON） |
| AI | https://toolapi.org/for-ai.json |
| AI | https://toolapi.org/discover.json |

## 0.2 fail2ban

七台 VPS 安装 fail2ban，`ignoreip` 包含集群 7 IP + `wzm.show` + 189 跳板，**白名单 IP 不会被 ban**，不影响 SSH 管理。

```bash
# 在 189 执行
bash ops/deploy-fail2ban-all.sh
```

## 1. 架构概览

```
AI Agent (Cursor / Claude / MCP Inspector)
      │  MCP SSE / Streamable HTTP
      │  REST / OpenAPI
      ▼
Cloudflare（HTTPS 443 · CDN · WAF）
      │  7 条 Tunnel
      ▼
127.0.0.1:8080  FastAPI + MCP（/opt/toolapi）
      │
管理机 192.168.199.189（部署 · CF API · 验证）
```

| 子域 | SITE | VPS IP | 系统 | MCP 工具数 |
|------|------|--------|------|-----------|
| `toolapi.org` / `www` | hub | 140.246.38.7 | Ubuntu 18.04 | **57（全部）** |
| `cron` | cron | 101.91.166.23 | Ubuntu 22.04 | 5 |
| `json` | json | 101.91.211.160 | Ubuntu 22.04 | 11 |
| `remote` | remote | 203.33.214.114 | Ubuntu 18.04 | 7 |
| `time` | time | 140.246.12.16 | Ubuntu 18.04 | 4 |
| `hash` | hash | 140.246.61.219 | Ubuntu 18.04 | 18 |
| `regex` | regex | 101.91.161.1 | Ubuntu 22.04 | 12 |

**推荐 AI 入口**：
- 能力清单：`https://toolapi.org/for-ai.json`
- MCP 连接：`https://toolapi.org/sse`（hub 聚合 **57** 个 MCP 工具 + **4** 个只读资源）

---

## 2. 已实现

### 2.1 基础设施

- [x] 7 台 VPS 清理 + Beszel Agent
- [x] 管理机 189：Beszel、`~/toolapi/`、门户 8400
- [x] FastAPI 部署（Python 3.8 / 3.10）
- [x] Cloudflare Tunnel × 7 + 橙云 DNS
- [x] 公网 8 地址 HTTPS 可用
- [x] Cloudflare **AI 缓存规则**（`for-ai.json` 等 1h 边缘缓存，已验证 `Cf-Cache-Status: HIT`）
- [x] Cloudflare **AI Bot 放行**（WAF skip：OAI/Perplexity/Claude/GPTBot/Cursor/MCP 等 UA）
- [x] Cloudflare **发现路径配置**（`/for-ai.json`、`/sse`、`/mcp` 等安全级别降低）

### 2.2 REST API（`/api/v1/*`）

| 分类 | 工具名 |
|------|--------|
| cron | `cron_parse`, `cron_validate`, `cron_semantic_validate`, `cron_next_runs`, `cron_describe` |
| json/yaml/xml | `json_*`, `csv_*`, `yaml_*`, `xml_*`, `jsonpath_query` |
| time | `time_now`, `time_convert`, `timezone_convert`, `timezone_list` |
| regex/text/convert | `regex_test`, `regex_replace`, `text_*`, `color_convert`, `unit_*`, `markdown_to_html`, `html_to_markdown` |
| hash/encode/id | `hash_*`, `base64_*`, `url_*`, `html_*`, `hex_*`, `uuid_generate` (v1–v5), `uuid_parse`, `nanoid_generate`, `radix_convert`, `qr_generate`, `password_generate`, `jwt_decode` |
| reference/network | `remote_matrix`, `url_parse`, `http_status_lookup`, `semver_parse`, `cidr_*`, `ip_geolocation` |

**MCP Resources**（`resources/read`）：HTTP 状态码、MIME 类型、AI 爬虫 UA、远程桌面对比表。

另有 `/docs`、`/openapi.json`（FastAPI 自动生成）。

### 2.3 MCP（Model Context Protocol）✅

Hub：**57 tools** + **4 resources**

| 端点 | 传输 | 说明 |
|------|------|------|
| `GET /sse` | SSE | Cursor / Claude 远程 MCP 连接 |
| `POST /message?sessionId=` | SSE 配套 | JSON-RPC 消息通道 |
| `POST /mcp` | Streamable HTTP | 无状态 `tools/list`、`tools/call` |
| `GET /mcp` | 元数据 | 传输方式与工具数量 |

支持 JSON-RPC 方法：`initialize`、`tools/list`、`tools/call`、`ping`、`resources/list`、`prompts/list`。

**Cursor 配置**（见 `cursor-mcp.example.json`）：

```json
{
  "mcpServers": {
    "toolapi": {
      "url": "https://toolapi.org/sse"
    }
  }
}
```

**验证示例**：

```bash
curl -X POST https://toolapi.org/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'

curl -X POST https://toolapi.org/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"hash_md5","arguments":{"text":"hello"}}}'
```

### 2.4 AI / SEO 发现端点

| 路径 | 位置 | 说明 |
|------|------|------|
| `/for-ai.json` | hub | **AI 能力清单（JSON，推荐爬虫读取）** |
| `/for-ai.txt` | hub | AI 可读服务说明（纯文本） |
| `/schemas/for-ai-v1.json` | hub | for-ai.json JSON Schema |
| `/MCP-REGISTRY.md` | hub | MCP 公共目录提交格式说明 |
| `/llms.txt` | 全站 | 站点地图 + MCP 链接 |
| `/llms-full.txt` | hub | 完整 Markdown 文档 |
| `/robots.txt` | 全站 | 检索爬虫 Allow；训练爬虫 Disallow |
| `/sitemap.xml` | hub | URL 列表 |
| `/openapi-index.json` | hub | 各服务 OpenAPI + MCP 链接 |
| `/schema.jsonld` | hub | JSON-LD（SoftwareApplication + WebAPI） |
| `/.well-known/mcp.json` | 全站 | MCP 发现元数据 |
| `/api/v1/tools` | 全站 | JSON 工具清单 + inputSchema |
| `/index.html` | hub | 人类首页（含 JSON-LD） |

### 2.5 代码结构

```
toolapi/app/
├── main.py           # FastAPI 路由 + REST + AI 发现端点
├── tool_registry.py  # 57 工具定义与 invoke
├── ai_catalog.py     # for-ai.json / for-ai.txt 生成
├── devutils_extra.py # YAML/XML、nanoid、CIDR、时区
├── convert_extra.py  # 颜色、单位换算
├── cron_extra.py     # Cron 语义/下次执行/自然语言描述
├── format_extra.py   # 进制、QR、Markdown/HTML
├── uuid_extra.py     # UUID v1–v5 生成与解析
├── json_extra.py     # JSONPath 查询
├── regex_extra.py    # 正则替换
├── ip_geo.py         # IP 地理（ipwho.is / ip-api.com）
├── mcp_transport.py  # MCP SSE + Streamable HTTP（v1.5.0）
├── reference_data.py # MCP 静态资源
├── llms_full.py      # llms-full.txt 生成
└── schemas/for-ai-v1.json

toolapi/（仓库根）
├── MCP-REGISTRY.md   # MCP 公共目录提交格式说明
├── cloudflare_ai_rules.py / cloudflare-ai-rules.sh
└── cloudflare-setup.sh
```

依赖：`fastapi`、`uvicorn`、`PyYAML`、`pytz`、`croniter`、`qrcode`、`markdown`、`html2text`、`jsonpath-ng`

### 2.6 运维脚本

| 脚本 | 用途 |
|------|------|
| `deploy-all.sh` / `deploy-one.sh` | 全量部署 |
| `update-app.sh` | 热更新 Python 模块 + pip 依赖 |
| `verify-all.sh` | 本地 + 公网 + MCP 测试 |
| `cloudflare-setup.sh` | CF Tunnel + DNS API |
| `cloudflare-ai-rules.sh` | AI 缓存 + Bot 放行（`source ~/.cloudflare.env` 后执行） |
| `cloudflare_ai_rules.py` | 同上（Python 实现，189 已配置） |
| `install-cloudflared-from-hub.sh` | 分发 cloudflared 二进制 |
| `cursor-mcp.example.json` | Cursor MCP 配置示例 |

### 2.7 工具扩充历程（57 工具）

| 批次 | 新增能力 | 工具示例 |
|------|----------|----------|
| v1.0 | 基础 REST + MCP | cron、json、hash、regex、time |
| v1.1 | devutils 风格 | YAML/XML、nanoid、CIDR、时区 |
| v1.2 | 换算与网络 | 颜色、单位、`ip_geolocation`、Cron 语义 |
| v1.3 | 内容与 Cron | `cron_next_runs`、进制、QR、Markdown/HTML |
| v1.4 | 查询与 UUID | JSONPath、`regex_replace`、`uuid_parse`、Cron 描述 |
| v1.5 | AI 发现 | `for-ai.json`、`ai_catalog.py`、CF 边缘策略 |

---

## 3. 未实现 / 待完善

### 3.1 功能

| 优先级 | 项 | 说明 |
|--------|-----|------|
| P1 | ~~**各子域 HTML 文档页**~~ | ✅ 基础 landing + v1.9.3 用例增强 |
| P2 | **API Key / 限流** | 免费档 + 付费；CF Rate Limiting |
| P2 | **MCP prompts 扩展** | resources 已有 4 项；prompts 仍为空 |
| P3 | **变现** | Stripe、用量统计 |
| P3 | **R2 静态资源** | 图标、文档 CDN |
| P3 | **中文 SEO 教程页** | §11 GEO 长尾 |

### 3.2 安全与运维

| 优先级 | 项 | 说明 |
|--------|-----|------|
| P0 | **轮换 CF API Token** | 当前 Token 可用但曾在聊天泄露，建议换新 |
| P0 | **修改 7 台 root 密码** | 仍为默认值 |
| P1 | **限制 Beszel 45876** | 仅 189 可访问 |
| P1 | ~~**CF 缓存 + Bot 放行**~~ | ✅ 已通过 `cloudflare_ai_rules.py` 应用 |
| P2 | **SSH 不稳定** | hub / remote 偶发 Connection closed |
| P2 | **verify-all 定时任务** | 189 crontab 每日巡检 |
| P3 | **Beszel 告警** | API 错误率 |

---

## 4. 常用操作

```bash
# 189 上热更新全部 7 台
bash ~/toolapi/update-app.sh

# 全量验证（含 for-ai.json、MCP）
bash ~/toolapi/verify-all.sh

# 重新应用 CF AI 规则（换 Token 后）
source ~/.cloudflare.env && python3 ~/toolapi/cloudflare_ai_rules.py
```

---

## 5. 公网入口速查

| URL | 用途 |
|-----|------|
| https://toolapi.org/for-ai.json | **AI 能力清单（首选）** |
| https://toolapi.org/for-ai.txt | AI 纯文本说明 |
| https://toolapi.org/MCP-REGISTRY.md | MCP 目录提交格式 |
| https://toolapi.org/sse | **MCP 主入口（57 工具）** |
| https://toolapi.org/mcp | MCP Streamable HTTP |
| https://toolapi.org/llms-full.txt | 完整 AI 文档 |
| https://toolapi.org/openapi-index.json | OpenAPI 索引 |
| https://cron.toolapi.org/sse | Cron MCP（5 工具） |
| https://hash.toolapi.org/sse | Hash/UUID/QR MCP（18 工具） |

---

## 6. 建议下一步

1. **安全加固**：轮换 CF Token、修改 7 台 root 密码、限制 Beszel 45876  
2. `verify-all.sh` 加入 189 crontab 每日巡检  
3. 子域 HTML 文档页 + 中文 GEO 教程内容  
4. API Key 限流与变现（Stripe）  
5. 向 MCP 公共目录提交（见 `MCP-REGISTRY.md`）

---

## 7. 文件索引

| 文件 | 说明 |
|------|------|
| `TOOLAPI.md` | 本文件（架构 / 工具 / 待办） |
| `MCP-REGISTRY.md` | MCP 目录格式与提交清单 |
| `cursor-mcp.example.json` | Cursor 连接示例 |
| `cloudflare.env.example` | CF 凭证模板（勿提交真实 `.env`） |

勿提交 `~/.cloudflare.env` 及任何密钥。
