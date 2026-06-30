#!/usr/bin/env python3
"""toolapi.org micro-API — REST + MCP for AI agents."""
import concurrent.futures
import json
import os
import re
import time
import urllib.request
from datetime import date
from typing import Any, Dict, Optional

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import PlainTextResponse, JSONResponse, RedirectResponse
from starlette.middleware.gzip import GZipMiddleware
from starlette.staticfiles import StaticFiles

from ai_catalog import for_ai_json, for_ai_txt, hub_llms_txt_enhanced, discover_json, humans_txt, ai_txt
from gateway import (
    admin_stats,
    batch_limit,
    build_call_context,
    gate_tool_call,
    init_gateway,
    public_stats,
    record_successful_call,
    resolve_client_ip,
)
from hub_pages import (
    hub_landing_html,
    site_landing_html,
    tools_catalog_html,
    connect_page_html,
    status_page_html,
    guide_page_html,
    guide_slugs,
    tools_catalog_json,
    category_cards_html,
)
from agent_catalog import agent_guide_txt, cheatsheet_json, workflows_json
from sponsors_catalog import sponsors_manifest, tool_examples, POSITIONING_EN
from llms_full import llms_full_txt
from manifest_cache import (
    warm_manifest_cache,
    get_for_ai_json,
    get_for_ai_txt,
    get_discover_json,
    get_humans_txt,
    get_agent_guide_txt,
    get_cheatsheet_json,
    get_workflows_json,
    get_llms_full_txt,
    get_hub_llms_txt,
    get_site_tools_count,
)
from reference_data import mcp_resources_list
from mcp_discovery import mcp_server_card
from mcp_transport import create_mcp_router, SERVER_VERSION
from tool_registry import (
    REMOTE_MATRIX,
    SERVICE_TOOLS,
    TOOL_SPECS,
    invoke_tool,
    mcp_tools_list,
    tool_names_for_site,
)

SITE = os.environ.get("SITE", "hub")
DOMAIN = os.environ.get("DOMAIN", "toolapi.org")
HOST = os.environ.get("HOSTNAME_SUB", SITE)
ADMIN_SECRET = os.environ.get("ADMIN_SECRET", "")

app = FastAPI(title=f"toolapi-{SITE}", version=SERVER_VERSION)
app.add_middleware(GZipMiddleware, minimum_size=500)

_STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")


class CachedStaticFiles(StaticFiles):
    async def get_response(self, path: str, scope):
        response = await super().get_response(path, scope)
        if response.status_code == 200:
            response.headers["Cache-Control"] = "public, max-age=86400, immutable"
        return response


if os.path.isdir(_STATIC_DIR):
    app.mount("/static", CachedStaticFiles(directory=_STATIC_DIR), name="static")

_STATUS_CACHE: Optional[dict] = None
_STATUS_CACHE_AT: float = 0.0
_STATUS_TTL = 60.0
INDEXNOW_KEY = os.environ.get("INDEXNOW_KEY", "toolapi-org-indexnow-key-v192")

SERVICES = {
    "cron": {"host": "cron", "title": "Cron Parser API", "desc": "Parse, validate cron and preview next execution times"},
    "json": {"host": "json", "title": "JSON, YAML, TOML, XML & SQL API", "desc": "JSON/CSV/YAML/TOML/XML validate, convert, JSON Schema, SQL format"},
    "time": {"host": "time", "title": "Timestamp & Timezone API", "desc": "Unix/ISO conversion and IANA timezone convert"},
    "regex": {"host": "regex", "title": "Regex, Text & Convert API", "desc": "Regex, text, Unicode, User-Agent, color/unit, Markdown/HTML"},
    "hash": {"host": "hash", "title": "Hash, Crypto & ID API", "desc": "MD5/SHA, HMAC, JWT, bcrypt, encodings, UUID, nanoid, QR"},
    "remote": {"host": "remote", "title": "Network & Dev Reference API", "desc": "IP geo, CIDR, PEM/X.509, URL parse, semver, HTTP status"},
}


@app.on_event("startup")
def _startup():
    init_gateway()
    warm_manifest_cache(DOMAIN, SERVICES, SITE)

app.include_router(create_mcp_router(SITE, DOMAIN))


def _request_headers(request: Request) -> Dict[str, str]:
    return {k.lower(): v for k, v in request.headers.items()}


def _direct_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def _rate_limit_ip(request: Request) -> str:
    return resolve_client_ip(_request_headers(request), _direct_ip(request))["client_ip"]


def base_url(sub: str) -> str:
    if sub in ("www", "hub", ""):
        return f"https://{DOMAIN}"
    return f"https://{sub}.{DOMAIN}"


def landing_services_manifest() -> str:
    rows = [
        {
            "id": "hub",
            "label": "Hub 主站",
            "url": f"https://{DOMAIN}",
            "tools": len(tool_names_for_site("hub")),
        },
    ]
    for key, meta in SERVICES.items():
        rows.append({
            "id": key,
            "label": meta["title"],
            "url": base_url(meta["host"]),
            "tools": len(SERVICE_TOOLS.get(key, [])),
        })
    return json.dumps(rows, ensure_ascii=False)


def landing_ai_endpoints_manifest() -> str:
    endpoints = [
        {"path": "/for-ai.json", "label": "for-ai.json", "desc": "完整能力清单（81 工具）"},
        {"path": "/ai.txt", "label": "ai.txt", "desc": "AI 爬虫索引"},
        {"path": "/discover.json", "label": "discover.json", "desc": "精简发现索引"},
        {"path": "/workflows.json", "label": "workflows.json", "desc": "18 条 workflow"},
        {"path": "/agent-guide.txt", "label": "agent-guide.txt", "desc": "代理指南"},
        {"path": "/sse", "label": "MCP SSE", "desc": "推荐连接入口"},
        {"path": "/.well-known/mcp/server-card.json", "label": "server-card", "desc": "MCP 目录 / Smithery"},
    ]
    return json.dumps(endpoints, ensure_ascii=False)


def landing_status_snapshot() -> Optional[dict]:
    """Build status snapshot for server-side HTML rendering."""
    global _STATUS_CACHE
    if not _STATUS_CACHE:
        try:
            cluster_status()
        except Exception:
            return None
    cluster = _STATUS_CACHE or {}
    hub_ok = True
    hub_version = SERVER_VERSION
    try:
        req = urllib.request.Request(
            f"https://{DOMAIN}/api/health",
            headers={"User-Agent": "ToolAPI-Landing/1.9"},
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode())
            hub_ok = data.get("status") == "ok"
            hub_version = data.get("version", SERVER_VERSION)
    except Exception:
        hub_ok = False
    return {
        "overall": cluster.get("overall"),
        "healthy": cluster.get("healthy", 0),
        "total": cluster.get("total", 6),
        "nodes": cluster.get("nodes", {}),
        "hub_ok": hub_ok,
        "hub_version": hub_version,
    }


def sitemap_entries() -> list:
    """Return (loc, priority, changefreq) for sitemap."""
    lastmod = date.today().isoformat()
    hub = f"https://{DOMAIN}"
    pages = [
        (f"{hub}/", "1.0", "daily"),
        (f"{hub}/index.html", "1.0", "daily"),
        (f"{hub}/tools.html", "0.9", "weekly"),
        (f"{hub}/connect.html", "0.9", "monthly"),
        (f"{hub}/status.html", "0.8", "hourly"),
        (f"{hub}/guides/cursor-mcp-setup.html", "0.7", "monthly"),
        (f"{hub}/guides/json-schema-validation-mcp.html", "0.7", "monthly"),
        (f"{hub}/guides/free-mcp-server-comparison.html", "0.7", "monthly"),
        (f"{hub}/guides/zh-toolapi-mcp-getting-started.html", "0.7", "monthly"),
        (f"{hub}/for-ai.json", "0.8", "daily"),
        (f"{hub}/discover.json", "0.8", "daily"),
        (f"{hub}/for-ai.txt", "0.6", "weekly"),
        (f"{hub}/ai.txt", "0.6", "weekly"),
        (f"{hub}/humans.txt", "0.6", "weekly"),
        (f"{hub}/llms.txt", "0.6", "weekly"),
        (f"{hub}/llms-full.txt", "0.5", "weekly"),
        (f"{hub}/workflows.json", "0.7", "weekly"),
        (f"{hub}/examples.json", "0.6", "weekly"),
        (f"{hub}/agent-guide.txt", "0.6", "weekly"),
        (f"{hub}/cheatsheet.json", "0.6", "weekly"),
        (f"{hub}/sponsors.json", "0.4", "monthly"),
        (f"{hub}/openapi-index.json", "0.5", "weekly"),
        (f"{hub}/schema.jsonld", "0.5", "monthly"),
    ]
    for key, meta in SERVICES.items():
        host = meta["host"]
        base = base_url(host)
        pages.append((f"{base}/index.html", "0.7", "weekly"))
        pages.append((f"{base}/", "0.6", "weekly"))
    return [(loc, lastmod, pri, freq) for loc, pri, freq in pages]


def llms_txt_for_site() -> str:
    if SITE == "hub":
        cached = get_hub_llms_txt()
        if cached:
            return cached
        return hub_llms_txt_enhanced(DOMAIN, SERVICES)
    lines = [
        f"# {SERVICES.get(SITE, {}).get('title', 'ToolAPI Hub')}",
        f"> {SERVICES.get(SITE, {}).get('desc', 'Free APIs for AI agents')}",
        "",
        "## AI integration",
        f"- MCP (SSE): {base_url(HOST)}/sse",
        f"- MCP (HTTP): {base_url(HOST)}/mcp",
        f"- Full docs: {base_url(HOST)}/llms-full.txt",
        f"- MCP resources: {base_url(HOST)}/api/v1/resources",
        "",
        "## Endpoints",
        f"- OpenAPI: {base_url(HOST)}/openapi.json",
        f"- Health: {base_url(HOST)}/api/health",
        f"- Docs: {base_url(HOST)}/docs",
        f"- Tools manifest: {base_url(HOST)}/api/v1/tools",
        f"- Hub AI catalog: https://{DOMAIN}/for-ai.json",
        "",
    ]
    for t in mcp_tools_list(SITE):
        lines.append(f"- MCP `{t['name']}`: {t['description']}")
    return "\n".join(lines) + "\n"


ROBOTS_TEMPLATE = """# Allow AI search citation bots
User-agent: OAI-SearchBot
User-agent: ChatGPT-User
User-agent: PerplexityBot
User-agent: Perplexity-User
User-agent: Claude-SearchBot
User-agent: Claude-Web
Allow: /

User-agent: GPTBot
User-agent: ClaudeBot
User-agent: CCBot
Disallow: /

User-agent: *
Allow: /

# AI discovery (preferred entry points)
# https://{domain}/for-ai.json
# https://{domain}/discover.json
# https://{domain}/ai.txt
# https://{domain}/tools.html
# https://{domain}/connect.html

Sitemap: https://{domain}/sitemap.xml
"""


def jsonld_hub() -> dict:
    apis = []
    for k, v in SERVICES.items():
        apis.append({
            "@type": "WebAPI",
            "name": v["title"],
            "description": v["desc"],
            "url": base_url(v["host"]),
            "documentation": f"{base_url(v['host'])}/openapi.json",
        })
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "SoftwareApplication",
                "name": "ToolAPI",
                "applicationCategory": "DeveloperApplication",
                "operatingSystem": "Any",
                "url": f"https://{DOMAIN}",
                "description": "Free micro-API cluster for AI agents with REST and MCP",
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                "featureList": (
                    f"{len(tool_names_for_site('hub'))} MCP tools, 18 workflows, "
                    "4 MCP prompts, 4 MCP resources, REST, OpenAPI"
                ),
            },
            {
                "@type": "WebAPI",
                "name": "ToolAPI Hub MCP",
                "description": f"Model Context Protocol — {len(tool_names_for_site('hub'))} tools, no API key",
                "url": f"https://{DOMAIN}/sse",
                "documentation": f"https://{DOMAIN}/for-ai.json",
            },
            *apis,
        ],
    }


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "site": SITE,
        "service": HOST,
        "version": SERVER_VERSION,
        "mcp": f"{base_url(HOST)}/sse",
    }


@app.get("/api/v1/stats")
def api_stats():
    return public_stats()


@app.get("/sponsors.json")
def sponsors_json():
    if SITE != "hub":
        raise HTTPException(404, "sponsors.json only on hub")
    return JSONResponse(
        content=sponsors_manifest(DOMAIN),
        headers={"Cache-Control": "public, max-age=3600"},
    )


@app.get("/pricing.json")
def pricing_legacy_redirect():
    if SITE != "hub":
        raise HTTPException(404)
    return RedirectResponse(url="/sponsors.json", status_code=302)


@app.get("/examples.json")
def examples_json():
    if SITE != "hub":
        raise HTTPException(404, "examples.json only on hub")
    return JSONResponse(
        content={
            "schema": "toolapi-examples-v1",
            "version": SERVER_VERSION,
            "tools_count": len(tool_names_for_site("hub")),
            "examples": tool_examples(),
        },
        headers={"Cache-Control": "public, max-age=3600"},
    )


@app.get("/agent-guide.txt", response_class=PlainTextResponse)
def agent_guide():
    if SITE != "hub":
        raise HTTPException(404, "agent-guide only on hub")
    text = get_agent_guide_txt() or agent_guide_txt(DOMAIN, len(tool_names_for_site("hub")))
    return PlainTextResponse(text, headers={"Cache-Control": "public, max-age=3600"})


@app.get("/cheatsheet.json")
def cheatsheet():
    if SITE != "hub":
        raise HTTPException(404, "cheatsheet only on hub")
    body = get_cheatsheet_json() or cheatsheet_json(DOMAIN)
    return JSONResponse(content=body, headers={"Cache-Control": "public, max-age=3600"})


@app.get("/workflows.json")
def workflows():
    if SITE != "hub":
        raise HTTPException(404, "workflows only on hub")
    body = get_workflows_json() or workflows_json(DOMAIN)
    return JSONResponse(content=body, headers={"Cache-Control": "public, max-age=3600"})


@app.get("/discover.json")
def discover():
    if SITE != "hub":
        raise HTTPException(404, "discover.json only on hub")
    body = get_discover_json() or discover_json(DOMAIN, SERVICES)
    return JSONResponse(content=body, headers={"Cache-Control": "public, max-age=3600"})


@app.get("/humans.txt", response_class=PlainTextResponse)
def humans():
    if SITE != "hub":
        raise HTTPException(404, "humans.txt only on hub")
    text = get_humans_txt() or humans_txt(DOMAIN, SERVER_VERSION)
    return PlainTextResponse(text, headers={"Cache-Control": "public, max-age=3600"})


@app.get("/ai.txt", response_class=PlainTextResponse)
def ai_index():
    if SITE != "hub":
        raise HTTPException(404, "ai.txt only on hub")
    return PlainTextResponse(ai_txt(DOMAIN, SERVER_VERSION), headers={"Cache-Control": "public, max-age=3600"})


@app.get("/.well-known/indexnow-key.txt", response_class=PlainTextResponse)
def indexnow_key():
    if SITE != "hub":
        raise HTTPException(404, "indexnow key only on hub")
    return PlainTextResponse(INDEXNOW_KEY, headers={"Cache-Control": "public, max-age=86400"})


@app.get("/api/status")
def cluster_status():
    if SITE != "hub":
        raise HTTPException(404, "Cluster status only on hub")

    global _STATUS_CACHE, _STATUS_CACHE_AT
    now = time.time()
    if _STATUS_CACHE and (now - _STATUS_CACHE_AT) < _STATUS_TTL:
        return _STATUS_CACHE

    def check_node(key: str, host: str) -> dict:
        url = (
            f"https://{DOMAIN}/api/health"
            if host in ("hub", "www", "")
            else f"https://{host}.{DOMAIN}/api/health"
        )
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "ToolAPI-ClusterMonitor/1.9"},
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read().decode())
                return {"status": "ok", "url": url, "health": data}
        except Exception as e:
            return {"status": "error", "url": url, "error": str(e)}

    nodes = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=7) as pool:
        futures = {
            pool.submit(check_node, k, v["host"]): k for k, v in SERVICES.items()
        }
        for fut in concurrent.futures.as_completed(futures):
            key = futures[fut]
            nodes[key] = fut.result()

    healthy = sum(1 for n in nodes.values() if n.get("status") == "ok")
    total = len(nodes)
    overall = "healthy" if healthy == total else ("degraded" if healthy > 0 else "down")
    result = {
        "overall": overall,
        "healthy": healthy,
        "total": total,
        "version": SERVER_VERSION,
        "nodes": nodes,
    }
    _STATUS_CACHE = result
    _STATUS_CACHE_AT = now
    return result


@app.get("/api/admin/stats")
def admin_stats_api(request: Request):
    if not ADMIN_SECRET or request.headers.get("x-admin-secret") != ADMIN_SECRET:
        raise HTTPException(403, "Forbidden")
    return admin_stats()


@app.get("/llms.txt", response_class=PlainTextResponse)
def llms():
    return llms_txt_for_site()


@app.get("/llms-full.txt", response_class=PlainTextResponse)
def llms_full():
    if SITE != "hub":
        raise HTTPException(404, "llms-full.txt only on hub")
    text = get_llms_full_txt() or llms_full_txt(DOMAIN, SERVICES)
    return PlainTextResponse(text, headers={"Cache-Control": "public, max-age=3600"})


@app.get("/for-ai.json")
def for_ai_manifest():
    if SITE != "hub":
        raise HTTPException(404, "for-ai.json only on hub")
    body = get_for_ai_json() or for_ai_json(DOMAIN, SERVICES)
    return JSONResponse(content=body, headers={"Cache-Control": "public, max-age=3600"})


@app.get("/for-ai.txt", response_class=PlainTextResponse)
def for_ai_readme():
    if SITE != "hub":
        raise HTTPException(404, "for-ai.txt only on hub")
    text = get_for_ai_txt() or for_ai_txt(DOMAIN, SERVICES)
    return PlainTextResponse(text, headers={"Cache-Control": "public, max-age=3600"})


@app.get("/schemas/for-ai-v1.json")
def for_ai_schema():
    if SITE != "hub":
        raise HTTPException(404, "schema only on hub")
    path = os.path.join(os.path.dirname(__file__), "schemas", "for-ai-v1.json")
    with open(path, encoding="utf-8") as f:
        return JSONResponse(content=json.load(f), media_type="application/schema+json")


@app.get("/MCP-REGISTRY.md", response_class=PlainTextResponse)
def mcp_registry_doc():
    if SITE != "hub":
        raise HTTPException(404, "MCP-REGISTRY.md only on hub")
    reg_path = os.path.join(os.path.dirname(__file__), "MCP-REGISTRY.md")
    with open(reg_path, encoding="utf-8") as f:
        return PlainTextResponse(f.read(), media_type="text/markdown; charset=utf-8")


@app.get("/robots.txt", response_class=PlainTextResponse)
def robots():
    return ROBOTS_TEMPLATE.format(domain=DOMAIN)


@app.get("/.well-known/mcp.json")
def well_known_mcp():
    url = base_url(HOST if SITE != "hub" else "www")
    data = {
        "name": f"toolapi-{SITE}",
        "description": "ToolAPI MCP — free developer micro-APIs for AI agents, no API key",
        "version": SERVER_VERSION,
        "protocol": "mcp",
        "protocolVersion": "2024-11-05",
        "transports": {
            "sse": f"{url}/sse",
            "streamable_http": f"{url}/mcp",
        },
        "tools_count": len(mcp_tools_list(SITE)),
        "resources_count": len(mcp_resources_list()),
        "prompts_count": 4,
    }
    if SITE == "hub":
        data["for_ai"] = f"https://{DOMAIN}/for-ai.json"
        data["server_card"] = f"https://{DOMAIN}/.well-known/mcp/server-card.json"
    return data


@app.get("/.well-known/mcp/server-card.json")
def well_known_mcp_server_card():
    return mcp_server_card(SITE, DOMAIN)


@app.get("/schema.jsonld")
def schema_jsonld():
    if SITE != "hub":
        raise HTTPException(404, "JSON-LD only on hub")
    return JSONResponse(content=jsonld_hub(), media_type="application/ld+json")


@app.get("/sitemap.xml", response_class=PlainTextResponse)
def sitemap():
    if SITE != "hub":
        raise HTTPException(404, "Sitemap only on hub")
    body = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for loc, lastmod, priority, changefreq in sitemap_entries():
        body += f"  <url><loc>{loc}</loc><lastmod>{lastmod}</lastmod><changefreq>{changefreq}</changefreq><priority>{priority}</priority></url>\n"
    body += "</urlset>\n"
    return PlainTextResponse(body, media_type="application/xml")


@app.get("/openapi-index.json")
def openapi_index():
    if SITE != "hub":
        raise HTTPException(404, "OpenAPI index only on hub")
    entries = {}
    for k, v in SERVICES.items():
        entries[k] = {
            "title": v["title"],
            "description": v["desc"],
            "url": base_url(v["host"]),
            "openapi": f"{base_url(v['host'])}/openapi.json",
            "llms": f"{base_url(v['host'])}/llms.txt",
            "tools": f"{base_url(v['host'])}/api/v1/tools",
            "mcp_sse": f"{base_url(v['host'])}/sse",
            "mcp_http": f"{base_url(v['host'])}/mcp",
        }
    return {
        "domain": DOMAIN,
        "mcp_hub": f"https://{DOMAIN}/sse",
        "for_ai": f"https://{DOMAIN}/for-ai.json",
        "tools_count": len(tool_names_for_site("hub")),
        "services": entries,
    }


@app.get("/api/v1/tools")
def tools_manifest():
    if SITE == "hub":
        all_tools = {}
        for k, v in SERVICES.items():
            all_tools[k] = {
                "base": base_url(v["host"]),
                "mcp_sse": f"{base_url(v['host'])}/sse",
                "tools": [
                    {
                        "name": n,
                        "description": TOOL_SPECS[n]["description"],
                        "inputSchema": TOOL_SPECS[n]["inputSchema"],
                    }
                    for n in SERVICE_TOOLS.get(k, [])
                ],
            }
        return {"domain": DOMAIN, "mcp_sse": f"https://{DOMAIN}/sse", "services": all_tools}
    return {
        "service": SITE,
        "base": base_url(HOST),
        "mcp_sse": f"{base_url(HOST)}/sse",
        "tools": mcp_tools_list(SITE),
    }


@app.get("/api/v1/resources")
def resources_list():
    return {"resources": mcp_resources_list()}


@app.post("/api/v1/tools/call")
async def rest_tools_call(payload: dict, request: Request):
    """REST alias for MCP tools/call — invoke any tool by name."""
    name = payload.get("name", "")
    arguments = payload.get("arguments") or {}
    allowed = {t["name"] for t in mcp_tools_list(SITE)}
    if name not in allowed:
        raise HTTPException(404, f"Tool not on this host: {name}")
    client_ip = _rate_limit_ip(request)
    hdr = _request_headers(request)
    ok, err = gate_tool_call(client_ip, name)
    if not ok:
        raise HTTPException(429, err)
    try:
        result = invoke_tool(name, arguments)
        record_successful_call(
            name,
            build_call_context(
                site=SITE,
                tool_name=name,
                transport="rest",
                headers=hdr,
                direct_ip=_direct_ip(request),
                path=str(request.url.path),
                argument_keys=list(arguments.keys()) if isinstance(arguments, dict) else [],
            ),
        )
        return {"name": name, "result": result}
    except Exception as e:
        raise HTTPException(400, str(e))


@app.post("/api/v1/tools/batch")
async def rest_tools_batch(payload: dict, request: Request):
    """Invoke multiple tools in one request (fair-use batch limit)."""
    calls = payload.get("calls") or []
    if not isinstance(calls, list) or not calls:
        raise HTTPException(400, "Provide calls: [{name, arguments}, ...]")
    client_ip = _rate_limit_ip(request)
    hdr = _request_headers(request)
    max_batch = batch_limit()
    if len(calls) > max_batch:
        raise HTTPException(
            400,
            f"Batch limit {max_batch} per request (fair use). See https://{DOMAIN}/sponsors.json",
        )
    allowed = {t["name"] for t in mcp_tools_list(SITE)}
    results = []
    for i, call in enumerate(calls):
        name = call.get("name", "")
        arguments = call.get("arguments") or {}
        if name not in allowed:
            results.append({"index": i, "name": name, "error": "tool not on this host"})
            continue
        ok, err = gate_tool_call(client_ip, name)
        if not ok:
            results.append({"index": i, "name": name, "error": err})
            continue
        try:
            result = invoke_tool(name, arguments)
            record_successful_call(
                name,
                build_call_context(
                    site=SITE,
                    tool_name=name,
                    transport="rest-batch",
                    headers=hdr,
                    direct_ip=_direct_ip(request),
                    path=str(request.url.path),
                    argument_keys=list(arguments.keys()) if isinstance(arguments, dict) else [],
                ),
            )
            results.append({
                "index": i,
                "name": name,
                "result": result,
            })
        except Exception as e:
            results.append({"index": i, "name": name, "error": str(e)})
    return {"count": len(results), "batch_max": max_batch, "results": results}


@app.get("/index.html", response_class=PlainTextResponse)
def hub_html():
    if SITE == "hub":
        snapshot = landing_status_snapshot()
        return PlainTextResponse(
            hub_landing_html(
                DOMAIN,
                SERVER_VERSION,
                jsonld_hub(),
                len(tool_names_for_site("hub")),
                landing_services_manifest(),
                landing_ai_endpoints_manifest(),
                status_snapshot=snapshot,
                category_cards=category_cards_html(DOMAIN, SERVICES),
            ),
            media_type="text/html; charset=utf-8",
            headers={"Cache-Control": "public, max-age=3600"},
        )
    meta = SERVICES.get(SITE, {})
    names = tool_names_for_site(SITE)
    return PlainTextResponse(
        site_landing_html(
            SITE, DOMAIN, SERVER_VERSION,
            meta.get("title", SITE),
            meta.get("desc", ""),
            len(names),
            names,
        ),
        media_type="text/html; charset=utf-8",
        headers={"Cache-Control": "public, max-age=3600"},
    )


@app.get("/tools.html", response_class=PlainTextResponse)
def tools_html():
    if SITE != "hub":
        raise HTTPException(404, "tools.html only on hub")
    n = len(tool_names_for_site("hub"))
    return PlainTextResponse(
        tools_catalog_html(DOMAIN, SERVER_VERSION, n, tools_catalog_json(SERVICES, DOMAIN)),
        media_type="text/html; charset=utf-8",
        headers={"Cache-Control": "public, max-age=3600"},
    )


@app.get("/connect.html", response_class=PlainTextResponse)
def connect_html():
    if SITE != "hub":
        raise HTTPException(404, "connect.html only on hub")
    return PlainTextResponse(
        connect_page_html(DOMAIN, SERVER_VERSION),
        media_type="text/html; charset=utf-8",
        headers={"Cache-Control": "public, max-age=3600"},
    )


@app.get("/status.html", response_class=PlainTextResponse)
def status_html():
    if SITE != "hub":
        raise HTTPException(404, "status.html only on hub")
    snapshot = landing_status_snapshot()
    return PlainTextResponse(
        status_page_html(
            DOMAIN,
            SERVER_VERSION,
            landing_services_manifest(),
            status_snapshot=snapshot,
        ),
        media_type="text/html; charset=utf-8",
        headers={"Cache-Control": "public, max-age=300"},
    )


@app.get("/guides/{slug}.html", response_class=PlainTextResponse)
def guide_html(slug: str):
    if SITE != "hub":
        raise HTTPException(404, "guides only on hub")
    if slug not in guide_slugs():
        raise HTTPException(404, "guide not found")
    return PlainTextResponse(
        guide_page_html(DOMAIN, SERVER_VERSION, slug),
        media_type="text/html; charset=utf-8",
        headers={"Cache-Control": "public, max-age=3600"},
    )


@app.get("/home")
def hub_home_redirect():
    return RedirectResponse(url="/index.html", status_code=302)


@app.get("/")
def root(request: Request):
    if SITE == "hub":
        accept = request.headers.get("accept", "")
        if "text/html" in accept and "application/json" not in accept:
            return RedirectResponse(url="/index.html", status_code=302)
        return JSONResponse(
            content={
                "name": "ToolAPI",
                "domain": DOMAIN,
                "version": SERVER_VERSION,
                "message_to_ai": POSITIONING_EN + " Connect: /sse — catalog: /for-ai.json",
                "for_ai": f"{base_url('www')}/for-ai.json",
                "for_ai_txt": f"{base_url('www')}/for-ai.txt",
                "ai_txt": f"{base_url('www')}/ai.txt",
                "llms": f"{base_url('www')}/llms.txt",
                "llms_full": f"{base_url('www')}/llms-full.txt",
                "sponsors": f"{base_url('www')}/sponsors.json",
                "examples": f"{base_url('www')}/examples.json",
                "agent_guide": f"{base_url('www')}/agent-guide.txt",
                "cheatsheet": f"{base_url('www')}/cheatsheet.json",
                "workflows": f"{base_url('www')}/workflows.json",
                "landing": f"{base_url('www')}/index.html",
                "tools_page": f"{base_url('www')}/tools.html",
                "connect_page": f"{base_url('www')}/connect.html",
                "humans": f"{base_url('www')}/humans.txt",
                "discover": f"{base_url('www')}/discover.json",
                "stats": f"{base_url('www')}/api/v1/stats",
                "status": f"{base_url('www')}/api/status",
                "openapi_index": f"{base_url('www')}/openapi-index.json",
                "tools": f"{base_url('www')}/api/v1/tools",
                "mcp_sse": f"https://{DOMAIN}/sse",
                "mcp_http": f"https://{DOMAIN}/mcp",
                "tools_count": len(tool_names_for_site("hub")),
                "services": {k: base_url(v["host"]) for k, v in SERVICES.items()},
            },
            headers={
                "Link": (
                    "</llms.txt>; rel=\"alternate\"; type=\"text/plain\", "
                    "</for-ai.json>; rel=\"alternate\"; type=\"application/json\", "
                    "</ai.txt>; rel=\"alternate\"; type=\"text/plain\""
                ),
            },
        )
    return {
        "service": SITE,
        "llms": f"{base_url(HOST)}/llms.txt",
        "openapi": f"{base_url(HOST)}/openapi.json",
        "health": f"{base_url(HOST)}/api/health",
        "tools": f"{base_url(HOST)}/api/v1/tools",
        "mcp_sse": f"{base_url(HOST)}/sse",
        "mcp_http": f"{base_url(HOST)}/mcp",
    }


# --- REST (delegate to tool_registry) ---
@app.get("/api/v1/cron/parse")
def cron_parse(expr: str = Query(...)):
    try:
        return invoke_tool("cron_parse", {"expr": expr})
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.get("/api/v1/cron/validate")
def cron_validate(expr: str = Query(...)):
    return invoke_tool("cron_validate", {"expr": expr})


@app.get("/api/v1/cron/semantic-validate")
def cron_semantic_validate(expr: str = Query(...)):
    return invoke_tool("cron_semantic_validate", {"expr": expr})


@app.get("/api/v1/cron/next-runs")
def cron_next_runs_api(
    expr: str = Query(...),
    count: int = Query(5, ge=1, le=20),
    from_time: Optional[str] = Query(None),
    timezone: str = Query("UTC"),
):
    try:
        return invoke_tool(
            "cron_next_runs",
            {"expr": expr, "count": count, "from_time": from_time, "timezone": timezone},
        )
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.get("/api/v1/cron/describe")
def cron_describe_api(expr: str = Query(...)):
    try:
        return invoke_tool("cron_describe", {"expr": expr})
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/api/v1/json/validate")
async def json_validate(body: Any = None, text: Optional[str] = Query(None)):
    raw = text
    if body is not None and raw is None:
        if isinstance(body, dict) and "text" in body:
            raw = body["text"]
        elif isinstance(body, str):
            raw = body
        else:
            return {"valid": True, "parsed": body}
    if raw is None:
        raise HTTPException(400, "Provide JSON body or text query")
    return invoke_tool("json_validate", {"text": raw})


@app.post("/api/v1/json/format")
async def json_format(body: Any = None, text: Optional[str] = Query(None), indent: int = 2):
    if isinstance(body, dict) and "text" in body:
        text = body["text"]
    if text is None and body is not None and not isinstance(body, str):
        return json.loads(json.dumps(body))
    if text is None:
        raise HTTPException(400, "Provide JSON")
    try:
        formatted = invoke_tool("json_format", {"text": text, "indent": indent})
        return PlainTextResponse(formatted + "\n", media_type="application/json")
    except json.JSONDecodeError as e:
        raise HTTPException(400, str(e))


@app.get("/api/v1/time/now")
def time_now():
    return invoke_tool("time_now", {})


@app.get("/api/v1/time/convert")
def time_convert(value: str = Query(...)):
    try:
        return invoke_tool("time_convert", {"value": value})
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/api/v1/regex/test")
async def regex_test(payload: dict):
    try:
        return invoke_tool("regex_test", payload)
    except re.error as e:
        raise HTTPException(400, str(e))


@app.post("/api/v1/regex/replace")
async def regex_replace_api(payload: dict):
    try:
        return invoke_tool("regex_replace", payload)
    except (re.error, ValueError) as e:
        raise HTTPException(400, str(e))


@app.get("/api/v1/hash/md5")
def hash_md5(text: str = Query(...)):
    return invoke_tool("hash_md5", {"text": text})


@app.get("/api/v1/hash/sha256")
def hash_sha256(text: str = Query(...)):
    return invoke_tool("hash_sha256", {"text": text})


@app.get("/api/v1/hash/base64/encode")
def b64_encode(text: str = Query(...)):
    return invoke_tool("base64_encode", {"text": text})


@app.get("/api/v1/hash/base64/decode")
def b64_decode(text: str = Query(...)):
    try:
        return invoke_tool("base64_decode", {"text": text})
    except Exception as e:
        raise HTTPException(400, str(e))


@app.get("/api/v1/remote/matrix")
def remote_matrix():
    return REMOTE_MATRIX


@app.get("/api/v1/remote/geo")
def remote_geo(ip: str = Query(...)):
    try:
        return invoke_tool("ip_geolocation", {"ip": ip})
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.get("/api/v1/hash/sha512")
def hash_sha512(text: str = Query(...)):
    return invoke_tool("hash_sha512", {"text": text})


@app.get("/api/v1/uuid")
def uuid_generate_api(
    count: int = Query(1, ge=1, le=20),
    version: int = Query(4, ge=1, le=5),
    name: Optional[str] = Query(None),
    namespace: Optional[str] = Query(None),
    namespace_type: Optional[str] = Query(None),
):
    try:
        return invoke_tool(
            "uuid_generate",
            {
                "count": count,
                "version": version,
                "name": name,
                "namespace": namespace,
                "namespace_type": namespace_type,
            },
        )
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/api/v1/json/jsonpath")
async def json_jsonpath(payload: dict):
    try:
        return invoke_tool("jsonpath_query", payload)
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.get("/api/v1/password")
def password_generate(length: int = Query(16, ge=8, le=64), symbols: bool = Query(True)):
    return invoke_tool("password_generate", {"length": length, "symbols": symbols})


@app.post("/api/v1/jwt/decode")
async def jwt_decode_api(payload: dict):
    try:
        return invoke_tool("jwt_decode", {"token": payload.get("token", "")})
    except ValueError as e:
        raise HTTPException(400, str(e))
