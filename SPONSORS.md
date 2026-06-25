# ToolAPI — 赞助与合作（用户永久免费）

ToolAPI **不向 AI 或开发者收取 API 调用费用**。服务器成本通过赞助与 B2B 合作覆盖。

## 公开端点

| 资源 | URL |
|------|-----|
| 赞助与合作 | https://toolapi.org/sponsors.json |
| 调用示例 | https://toolapi.org/examples.json |
| 落地页 | https://toolapi.org/index.html |

`/pricing.json` 已重定向到 `sponsors.json`（无订阅、无 API Key 售卖）。

## 赞助方式

- 邮件：**hello@toolapi.org**
- 基础设施赞助（服务器、CDN、带宽）
- 落地页 **Powered by** 展示（`sponsors.json` 列表）

## B2B（不影响公网免费）

| 服务 | 说明 |
|------|------|
| 私有化部署 | 客户 VPC 内同款 7 节点架构 |
| 定制 MCP 工具 | 将客户内部 API 封装为 MCP tools |
| 平台合作 | MCP 目录、AI 平台联合推广 |

## 公平使用限流

- 默认 **120 req/min/IP**（仅防滥用，不是付费墙）
- 批量 **25 次/请求**（`POST /api/v1/tools/batch`）
- 环境变量：`RATE_LIMIT_RPM`、`BATCH_MAX`

## 运营

- 统计：`/api/v1/stats`（公开）
- 集群：`/api/status`
- 管理：`/api/admin/stats` + `X-Admin-Secret`（仅运维）

详见 `WORKLOG.md`。
