# ToolAPI 工作日志

## v1.9.3 — 安全 + 状态页 + 门户 v2（2026-06-25）

### 安全
- `ops/setup-ssh-keys-all.sh` — 189 公钥 → 7 台 VPS
- `ops/lock-beszel-port.sh` — 45876 仅 189 + 集群
- `ops/ssh-config.example` — ProxyJump 别名
- Cockpit 已从 189 卸载；install/setup 模板移除 Cockpit

### 产品
- `/status.html` — 公开集群状态页
- `/guides/zh-toolapi-mcp-getting-started.html` — 中文 MCP 入门
- 子域 landing 增强（用例、面包屑、hreflang）

### 门户 189:8400
- Live 仪表盘（vps-live.json · 60s 刷新）
- 快捷运维区 + 脚本推荐首选
- `ops/sync-portal.py` / `deploy-via-189.py`

### 推广
- PulseMCP 待发邮件、Show HN / Reddit 文案
- GitHub README 徽章 + status 链接

### 运维
- crontab：inventory 每 30 分钟、verify-all 每日
- `ops/rotate-cf-token.md` Runbook

---

## v1.9.2 — 曝光增强（2026-06-24）

### 人类 SEO
- `/tools.html` — 81 工具可搜索目录（按 6 子域分类）
- `/connect.html` — Cursor/Claude 连接教程 + HowTo/FAQ JSON-LD
- `/guides/*.html` — 3 篇 SEO 短文
- `index.html` — 服务分类卡片、Copy/分享、服务端状态快照、hreflang

### AI 发现
- `/ai.txt` — AI 爬虫纯文本索引
- `server-card.json` — 4 prompts + discover/workflows/cheatsheet links
- 根路径 Accept 协商：浏览器 → index.html，AI → JSON

### 分发
- `ops/ping-indexnow.py` + `/.well-known/indexnow-key.txt`
- sitemap 含 lastmod、子域 index.html
- CF purge / 缓存规则覆盖新页面
- `promote/server.json` v1.9.2、`publish-registry.sh`
- vps-services.html 顶部 ToolAPI banner

---

## v1.9.1 — 性能与运维自动化（2026-06-25）

### 性能
- `manifest_cache.py` — 启动时预计算 for-ai / discover / workflows 等
- `GZipMiddleware` + 静态资源长缓存
- `api/status` 60s 内存缓存，探测超时 5s

### 修复
- remote 节点缺 `html2text` → 写入 `requirements.txt` 并全集群重装依赖
- CF purge 脚本修正 prefix 格式；规则已重新应用

### 运维（189 crontab）
- `*/5` `monitor-all.sh`
- `0 */6` `verify-v191.sh`
- `0 3` `collect-vps-inventory.sh`

### 子域
- 各子站 `/index.html` 人类说明页（hub 仍为完整落地页）

### VPS 门户
- `http://192.168.199.189:8400/services/vps-services.html`
- 自动采集 → `vps-live.json`

### 验收
- 集群 **6/6 healthy**，公网 `discover.json` → version **1.9.1**，tools **81**

---

## v1.9.1 — 落地页、fail2ban、AI 发现增强（2026-06-25）

### 给人看的页面

| URL | 说明 |
|-----|------|
| **https://toolapi.org/index.html** | 人类落地页（配图、OG、连接按钮） |
| https://toolapi.org/humans.txt | humans.txt 导航 |
| https://toolapi.org/ | **给 AI** — 返回 JSON，不是 HTML |

落地页资源：`app/static/toolapi-hero.png`、`toolapi-og.png`（AI 生图）

### fail2ban（7 台 VPS）

- **不影响 22 管理**：`ignoreip` 白名单内的 IP **永远不会被 ban**
- 主控白名单：`wzm.show` → **180.157.120.33**（脚本启动时自动解析）
- 集群互白：7 台公网 IP + `192.168.199.189`（189 跳板）+ `127.0.0.1/8`
- 脚本：`ops/install-fail2ban.sh`、`ops/deploy-fail2ban-all.sh`（在 189 执行）
- 默认：`maxretry=5`，`bantime=3600s`，仅 `sshd` jail
- hash 节点（Ubuntu 18）使用 `polling` 后端 + `/var/log/auth.log`（已修复）

### AI 可见性增强

| 新增/更新 | URL |
|-----------|-----|
| `discover.json` | https://toolapi.org/discover.json — 单文件发现索引 |
| `humans.txt` | https://toolapi.org/humans.txt |
| 落地页 OG / schema | `/static/toolapi-og.png` |
| sitemap | 含 discover、humans、index.html |
| robots.txt | 注释指向 for-ai / discover |
| Cloudflare | 缓存 discover、humans、index.html |
| 推广材料 | `promote/server.json` 1.9.0 / 81 工具 |

### 部署

```bash
# 本地 → 189 → hub
bash deploy-via-189.sh

# 全集群
bash remote-deploy-all.sh   # 在 189

# fail2ban
bash ops/deploy-fail2ban-all.sh   # 在 189
```

---

## v1.9.0 — 全面优化整理（2026-06-24）

### 工具 +2（79 → **81**）
| 工具 | 说明 |
|------|------|
| `json_schema_validate` | JSON Schema Draft-7 校验 |
| `semver_satisfies_batch` | 批量 semver 范围检查（最多 50 条） |

### Workflows：6 → **18**
分类：json · semver · cron · security · config · text · content · ids · debug · time · network

### MCP 资源 +1（8 → **9**）
- `toolapi://reference/json-schema-examples`

### MCP Prompts +1（3 → **4**）
- `validate-json-schema`

### 代码整理
- `agent_catalog_data.py` — workflows / cheatsheet 数据
- `json_schema_extra.py` — Schema 校验
- Cheatsheet `v2`、Workflows `v2`

### 依赖
- `jsonschema==4.17.3`

### 验证
```bash
bash ops/verify-v19.sh
```

### 端点
- https://toolapi.org/workflows.json — 18 workflows
- https://toolapi.org/cheatsheet.json
- `json_schema_validate` · `semver_satisfies_batch`
