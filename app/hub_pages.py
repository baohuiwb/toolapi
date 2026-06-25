"""Hub landing pages — humans, SEO, and conversion."""
import json
from typing import Any, Dict, List, Optional


_PAGE_CSS = """
    :root {
      --bg: #080c12; --bg2: #0f1419; --card: #141c28; --text: #e8edf4;
      --muted: #8b9cb3; --accent: #3d9eff; --accent2: #5eb8ff; --green: #3dd68c;
      --yellow: #f0c040; --red: #ff6b6b; --border: #243044; --glow: rgba(61,158,255,0.15);
    }
    * { box-sizing: border-box; }
    body { margin: 0; font-family: "Segoe UI", system-ui, sans-serif; background: var(--bg);
      color: var(--text); line-height: 1.65; }
    a { color: var(--accent2); text-decoration: none; }
    a:hover { text-decoration: underline; }
    .wrap { max-width: 980px; margin: 0 auto; padding: 0 1.25rem 3rem; }
    h1 { font-size: 2rem; margin: 0 0 0.5rem; font-weight: 700; letter-spacing: -0.02em; }
    h2 { font-size: 1rem; color: var(--accent2); margin: 1.5rem 0 0.75rem; }
    .muted { color: var(--muted); }
    .badges { display: flex; gap: 0.5rem; flex-wrap: wrap; margin-bottom: 1rem; }
    .badge { background: linear-gradient(135deg,#1a3a2a,#0d2818); color: var(--green);
      font-size: 0.72rem; font-weight: 700; padding: 0.25rem 0.65rem; border-radius: 999px;
      border: 1px solid rgba(61,214,140,0.35); }
    .badge.blue { background: linear-gradient(135deg,#1a2a3a,#0d1828); color: var(--accent2);
      border-color: rgba(61,158,255,0.35); }
    .grid { display: grid; gap: 1rem; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); margin: 1.5rem 0; }
    .card { background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 1.25rem; }
    .card h3 { margin: 0 0 0.5rem; font-size: 0.95rem; color: var(--accent2); }
    .card ul { margin: 0; padding-left: 1.15rem; color: var(--muted); font-size: 0.88rem; }
    .btn { display: inline-block; padding: 0.65rem 1.25rem; border-radius: 10px; font-weight: 600;
      font-size: 0.9rem; text-decoration: none; cursor: pointer; border: none; }
    .btn-primary { background: linear-gradient(135deg,#2a7fd4,#3d9eff); color: #fff;
      box-shadow: 0 4px 20px rgba(61,158,255,0.3); }
    .btn-ghost { background: transparent; color: var(--accent2); border: 1px solid var(--border); }
    .cta-row { display: flex; gap: 0.75rem; flex-wrap: wrap; margin: 1.5rem 0; }
    pre, .code-block { background: #060a10; border: 1px solid var(--border); border-radius: 10px;
      padding: 1rem; font-size: 0.82rem; overflow-x: auto; color: #b8c8dc; position: relative; }
    .copy-row { display: flex; align-items: flex-start; gap: 0.5rem; }
    .copy-row pre { flex: 1; margin: 0; }
    footer { margin-top: 2.5rem; padding-top: 1.25rem; border-top: 1px solid var(--border);
      color: var(--muted); font-size: 0.82rem; }
    .nav-top { padding: 0.75rem 0; font-size: 0.85rem; color: var(--muted); }
    .search { width: 100%; max-width: 480px; padding: 0.65rem 1rem; border-radius: 10px;
      border: 1px solid var(--border); background: var(--card); color: var(--text); font-size: 0.95rem; margin-bottom: 1.5rem; }
    .tool-item { padding: 0.65rem 0; border-bottom: 1px solid var(--border); }
    .tool-item:last-child { border-bottom: none; }
    .tool-item code { color: var(--green); font-size: 0.88rem; }
    .cat-section { margin: 2rem 0; scroll-margin-top: 1rem; }
    .share-row { display: flex; gap: 0.5rem; flex-wrap: wrap; margin: 1rem 0; }
    .share-row a, .share-row button { font-size: 0.82rem; padding: 0.4rem 0.75rem;
      border-radius: 8px; border: 1px solid var(--border); background: var(--card); color: var(--accent2); }
    .faq dt { font-weight: 600; margin-top: 1rem; }
    .faq dd { margin: 0.35rem 0 0; color: var(--muted); }
    .hero-wrap { border-bottom: 1px solid var(--border);
      background: radial-gradient(ellipse 80% 60% at 50% -20%, var(--glow), transparent),
                  linear-gradient(180deg, var(--bg2) 0%, var(--bg) 100%); }
    .hero-img { width: 100%; max-height: 280px; object-fit: cover; display: block; opacity: 0.92; }
    .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 0.75rem; margin: 1.75rem 0; }
    .stat { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 0.85rem 1rem; }
    .stat b { display: block; font-size: 1.5rem; color: var(--green); font-weight: 700; }
    .stat span { font-size: 0.78rem; color: var(--muted); }
    .status-panel { margin: 1.75rem 0; background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 1.25rem; }
    .status-table { width: 100%; border-collapse: collapse; font-size: 0.82rem; }
    .status-table th { text-align: left; color: var(--muted); padding: 0.45rem 0.5rem; border-bottom: 1px solid var(--border); }
    .status-table td { padding: 0.5rem; border-bottom: 1px solid var(--border); }
    .status-dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 0.35rem; background: var(--muted); }
    .status-dot.ok { background: var(--green); }
    .status-dot.err { background: var(--red); }
    .pill { font-weight: 700; padding: 0.2rem 0.65rem; border-radius: 999px; background: #1a3a2a; color: var(--green); font-size: 0.75rem; }
    .pill.warn { background: #3a2a1a; color: var(--yellow); }
    .pill.err { background: #3a1a1a; color: var(--red); }
    .ai-note { margin: 1.5rem 0; padding: 1rem; background: rgba(61,158,255,0.08);
      border: 1px dashed rgba(61,158,255,0.35); border-radius: 10px; font-size: 0.88rem; color: var(--muted); }
    .sponsor { margin-top: 2rem; padding: 1.5rem; background: linear-gradient(135deg,#141c28,#101820);
      border: 1px solid var(--border); border-radius: 14px; }
    .embed-box { font-size: 0.82rem; color: var(--muted); margin-top: 1rem; }
"""


def _head(
    domain: str,
    title: str,
    description: str,
    canonical: str,
    extra_ld: Optional[List[Dict]] = None,
    jsonld: Optional[Dict] = None,
) -> str:
    og = f"https://{domain}/static/toolapi-og.png"
    ld_blocks = []
    if jsonld:
        ld_blocks.append(json.dumps(jsonld, ensure_ascii=False))
    if extra_ld:
        for block in extra_ld:
            ld_blocks.append(json.dumps(block, ensure_ascii=False))
    ld_html = "\n".join(f'  <script type="application/ld+json">{b}</script>' for b in ld_blocks)
    return f"""  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <meta name="keywords" content="MCP server, free MCP, Cursor MCP, AI agents, JSON Schema, cron, semver, toolapi">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="{canonical}">
  <link rel="alternate" hreflang="en" href="{canonical}">
  <link rel="alternate" hreflang="zh" href="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{canonical}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:image" content="{og}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="{og}">
  <link rel="alternate" type="application/json" href="/for-ai.json">
  <link rel="alternate" type="text/plain" href="/ai.txt">
{ld_html}"""


def _copy_btn_js() -> str:
    return """
    function copyText(id, btn) {
      const el = document.getElementById(id);
      const text = el ? (el.textContent || el.innerText) : '';
      navigator.clipboard.writeText(text).then(() => {
        if (btn) { const o = btn.textContent; btn.textContent = 'Copied!'; setTimeout(() => btn.textContent = o, 1500); }
      }).catch(() => {});
    }
    function copyPromo() {
      const t = document.getElementById('promo-text');
      if (t) copyText('promo-text', null);
    }
"""


def _render_status_rows(services: list, snapshot: Optional[dict]) -> tuple:
    """Return (overall_html, services_tbody, detail_text)."""
    if not snapshot:
        return ('<span class="pill">检测中…</span>', '', '正在检查节点…')
    overall = snapshot.get("overall", "unknown")
    healthy = snapshot.get("healthy", 0)
    total = snapshot.get("total", 6)
    hub_ok = snapshot.get("hub_ok", True)
    pill_cls = "" if overall == "healthy" else (" warn" if overall == "degraded" else " err")
    overall_html = f'<span class="pill{pill_cls}">{overall}</span>'
    detail = f"{healthy + (1 if hub_ok else 0)}/{total + 1} 节点正常 · 服务端快照"
    rows = []
    nodes = snapshot.get("nodes") or {}
    for s in services:
        sid = s["id"]
        ok, status, ver = False, "unknown", "—"
        if sid == "hub":
            ok = hub_ok
            status = "operational" if ok else "down"
            ver = snapshot.get("hub_version", "—")
        else:
            n = nodes.get(sid)
            if n and n.get("status") == "ok":
                ok, status = True, "operational"
                ver = (n.get("health") or {}).get("version", "—")
            elif n:
                status = "error"
        dot = "ok" if ok else "err"
        rows.append(
            f'<tr><td><strong>{s["label"]}</strong><div class="muted" style="font-size:0.75rem">{sid}</div></td>'
            f'<td>{s["tools"]}</td><td><span class="status-dot {dot}"></span>{status}</td><td>{ver}</td>'
            f'<td><a href="{s["url"]}/index.html">打开</a> · <a href="{s["url"]}/sse">MCP</a></td></tr>'
        )
    return overall_html, "\n".join(rows), detail


def hub_landing_html(
    domain: str,
    version: str,
    jsonld: Dict[str, Any],
    tools_count: int,
    services_manifest: str,
    ai_endpoints_manifest: str,
    status_snapshot: Optional[dict] = None,
    category_cards: str = "",
) -> str:
    ld = json.dumps(jsonld, ensure_ascii=False)
    og_url = f"https://{domain}/static/toolapi-og.png"
    hero_url = "/static/toolapi-hero.png"
    services = json.loads(services_manifest)
    overall_html, status_rows, status_detail = _render_status_rows(services, status_snapshot)
    snapshot_note = "服务端快照 · JS 每 60 分钟刷新" if status_snapshot else "打开时检测 · 每 60 分钟刷新"
    promo = (
        f"ToolAPI — https://{domain}\\n"
        f"Free MCP server (81 tools, 18 workflows, no API key).\\n"
        f"Discover: https://{domain}/discover.json\\n"
        f"MCP SSE: https://{domain}/sse"
    )
    cursor_cfg = json.dumps({"mcpServers": {"toolapi": {"url": f"https://{domain}/sse"}}}, indent=2)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>ToolAPI — Free MCP Infrastructure for AI Agents</title>
  <meta name="description" content="Permanently free public MCP server — {tools_count} developer tools for Cursor, Claude, AI agents. No API key. 永久免费。">
  <meta name="keywords" content="free MCP server, Cursor MCP, Claude MCP, AI agents, JSON Schema MCP, cron MCP">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="https://{domain}/index.html">
  <link rel="alternate" hreflang="en" href="https://{domain}/index.html">
  <link rel="alternate" hreflang="zh" href="https://{domain}/index.html">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://{domain}/index.html">
  <meta property="og:title" content="ToolAPI — Free MCP for AI Agents">
  <meta property="og:description" content="{tools_count} free MCP tools. No API key. Connect in Cursor with one URL.">
  <meta property="og:image" content="{og_url}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="{og_url}">
  <link rel="alternate" type="application/json" href="/for-ai.json">
  <link rel="alternate" type="text/plain" href="/ai.txt">
  <script type="application/ld+json">{ld}</script>
  <style>{_PAGE_CSS}</style>
</head>
<body>
  <div class="hero-wrap">
    <img class="hero-img" src="{hero_url}" alt="ToolAPI — free MCP infrastructure" width="1200" height="400">
    <div class="wrap" style="padding-bottom:0.5rem">
      <div class="badges">
        <span class="badge">{tools_count} Tools</span>
        <span class="badge">Free Forever · 永久免费</span>
        <span class="badge blue">No API Key</span>
        <span class="badge blue">v{version}</span>
      </div>
      <h1>ToolAPI</h1>
      <p class="muted" style="font-size:1.05rem;max-width:640px">Permanently free public MCP infrastructure for AI agents — developer micro-tools for Cursor, Claude, and custom bots. 面向 AI 代理的永久免费 MCP 公共基础设施。</p>
    </div>
  </div>

  <div class="wrap">
    <div class="stats">
      <div class="stat"><b id="calls-today">—</b><span>calls today</span></div>
      <div class="stat"><b>{tools_count}</b><span>MCP tools</span></div>
      <div class="stat"><b>18</b><span>workflows</span></div>
      <div class="stat"><b>7</b><span>edge nodes</span></div>
      <div class="stat"><b id="status-dot" style="color:var(--green)">●</b><span id="status-text">operational</span></div>
    </div>

    <div class="cta-row">
      <a class="btn btn-primary" href="/connect.html">Connect · 连接教程</a>
      <a class="btn btn-ghost" href="/tools.html">Browse {tools_count} Tools</a>
      <a class="btn btn-ghost" href="/sse">MCP SSE</a>
      <a class="btn btn-ghost" href="/for-ai.json">for-ai.json</a>
    </div>

    <div class="ai-note">
      <strong>人类：</strong><a href="/index.html">index.html</a> · <a href="/tools.html">tools.html</a> · <a href="/humans.txt">humans.txt</a><br>
      <strong>AI：</strong><a href="/">/</a> JSON · <a href="/for-ai.json">for-ai.json</a> · <a href="/discover.json">discover.json</a> · <a href="/ai.txt">ai.txt</a>
    </div>

    {category_cards}

    <section class="status-panel" id="status-panel">
      <h2 style="margin-top:0">服务可用性 · Service status</h2>
      <div style="display:flex;align-items:center;gap:0.75rem;margin-bottom:1rem;font-size:0.9rem">
        <span id="overall-pill">{overall_html}</span>
        <span id="overall-detail">{status_detail}</span>
      </div>
      <table class="status-table">
        <thead><tr><th>服务</th><th>工具</th><th>状态</th><th>版本</th><th>链接</th></tr></thead>
        <tbody id="status-services">{status_rows}</tbody>
      </table>
      <table class="status-table" style="margin-top:1rem">
        <thead><tr><th>AI 端点</th><th>HTTP</th><th>说明</th></tr></thead>
        <tbody id="status-ai"></tbody>
      </table>
      <p class="muted" style="font-size:0.75rem;margin-top:0.75rem" id="status-refresh">{snapshot_note}</p>
    </section>

    <div class="grid">
      <div class="card"><h3>MCP</h3><ul>
        <li><a href="/sse">/sse</a> · <a href="/mcp">/mcp</a></li>
        <li><a href="/for-ai.json">for-ai.json</a> · <a href="/discover.json">discover.json</a></li>
        <li><a href="/workflows.json">workflows.json</a> · <a href="/ai.txt">ai.txt</a></li>
      </ul></div>
      <div class="card"><h3>Guides</h3><ul>
        <li><a href="/connect.html">Connect MCP</a></li>
        <li><a href="/guides/cursor-mcp-setup.html">Cursor setup</a></li>
        <li><a href="/guides/zh-toolapi-mcp-getting-started.html">MCP 入门（中文）</a></li>
        <li><a href="/guides/json-schema-validation-mcp.html">JSON Schema</a></li>
        <li><a href="/guides/free-mcp-server-comparison.html">Why ToolAPI</a></li>
        <li><a href="/status.html">Status</a></li>
      </ul></div>
      <div class="card"><h3>Subdomains</h3><ul>
        <li><a href="https://cron.{domain}/index.html">Cron</a> · <a href="https://json.{domain}/index.html">JSON</a></li>
        <li><a href="https://time.{domain}/index.html">Time</a> · <a href="https://regex.{domain}/index.html">Regex</a></li>
        <li><a href="https://hash.{domain}/index.html">Hash</a> · <a href="https://remote.{domain}/index.html">Network</a></li>
      </ul></div>
    </div>

    <h2>Cursor — one line</h2>
    <div class="copy-row">
      <pre id="cursor-cfg">{cursor_cfg}</pre>
      <button class="btn btn-ghost" onclick="copyText('cursor-cfg', this)">Copy</button>
    </div>

    <h2>Share · 分享</h2>
    <div class="share-row">
      <a href="https://twitter.com/intent/tweet?text=Free%20MCP%20server%20with%2081%20tools%20%E2%80%94%20https%3A%2F%2Ftoolapi.org" target="_blank" rel="noopener">Twitter</a>
      <a href="https://www.reddit.com/submit?url=https%3A%2F%2Ftoolapi.org%2Findex.html&title=ToolAPI%20%E2%80%94%20Free%20MCP%20for%20AI%20Agents" target="_blank" rel="noopener">Reddit</a>
      <button type="button" onclick="copyPromo()">Copy promo text</button>
    </div>
    <pre id="promo-text" style="display:none">{promo}</pre>
    <div class="embed-box">
      Badge: <code>[![ToolAPI](https://{domain}/static/badge.svg)](https://{domain}/index.html)</code>
    </div>

    <section class="sponsor">
      <h2 style="margin-top:0;font-size:1.1rem">Free forever — support the project</h2>
      <p class="muted">ToolAPI will never charge for API calls. Sponsors help pay for servers.</p>
      <p><a href="/sponsors.json">sponsors.json</a> · <a href="/api/v1/stats">stats</a> · <a href="/MCP-REGISTRY.md">MCP Registry</a></p>
    </section>

    <footer>
      ToolAPI v{version} · <a href="/llms.txt">llms.txt</a> · <a href="/sitemap.xml">sitemap</a> · <a href="/schema.jsonld">schema.jsonld</a>
    </footer>
  </div>
  <script type="application/json" id="services-manifest">{services_manifest}</script>
  <script type="application/json" id="ai-endpoints-manifest">{ai_endpoints_manifest}</script>
  <script>
    {_copy_btn_js()}
    const SERVICES = JSON.parse(document.getElementById('services-manifest').textContent);
    const AI_ENDPOINTS = JSON.parse(document.getElementById('ai-endpoints-manifest').textContent);
    function statusCell(ok, text) {{
      return `<span class="status-dot ${{ok?'ok':'err'}}"></span>${{text}}`;
    }}
    function setOverall(overall, healthy, total) {{
      const pill = document.getElementById('overall-pill');
      const detail = document.getElementById('overall-detail');
      if (pill) pill.innerHTML = '<span class="pill' + (overall==='healthy'?'':overall==='degraded'?' warn':' err') + '">' + overall + '</span>';
      if (detail) detail.textContent = healthy + '/' + total + ' 节点 · Hub + AI 端点';
      const dot = document.getElementById('status-dot'), txt = document.getElementById('status-text');
      if (dot && txt) {{ txt.textContent = overall; dot.style.color = (overall==='healthy'||overall==='degraded')?'#3dd68c':'#ff6b6b'; }}
    }}
    async function checkAiEndpoint(item) {{
      try {{
        const r = await fetch(item.path, {{ method: item.path==='/mcp'?'POST':'GET',
          headers: item.path==='/mcp'?{{'Content-Type':'application/json'}}:{{}},
          body: item.path==='/mcp'?JSON.stringify({{jsonrpc:'2.0',id:1,method:'ping',params:{{}}}}):undefined,
          cache:'no-store' }});
        return {{ ok: r.ok || (item.path==='/sse' && r.status<500), code: r.status }};
      }} catch(e) {{ return {{ ok:false, code:'—' }}; }}
    }}
    async function loadServiceStatus() {{
      let cluster = {{ overall:'unknown', healthy:0, total:0, nodes:{{}} }};
      try {{ cluster = await fetch('/api/status',{{cache:'no-store'}}).then(r=>r.json()); }} catch(e) {{}}
      const tbody = document.getElementById('status-services');
      const rows = [];
      for (const s of SERVICES) {{
        let ok=false, status='error', ver='—';
        if (s.id==='hub') {{
          try {{ const h = await fetch('/api/health',{{cache:'no-store'}}).then(r=>r.json());
            ok=h.status==='ok'; status=ok?'operational':'down'; ver=h.version||'—'; }} catch(e) {{}}
        }} else {{
          const n = cluster.nodes && cluster.nodes[s.id];
          if (n && n.status==='ok') {{ ok=true; status='operational'; ver=(n.health&&n.health.version)||'—'; }}
          else if (n) status='error';
        }}
        rows.push(`<tr><td><strong>${{s.label}}</strong></td><td>${{s.tools}}</td><td>${{statusCell(ok,status)}}</td><td>${{ver}}</td><td><a href="${{s.url}}/index.html">打开</a></td></tr>`);
      }}
      if (tbody) tbody.innerHTML = rows.join('');
      const hubOk = rows.length && rows[0].includes('operational');
      const subOk = cluster.healthy||0, subTotal = cluster.total||6;
      const overall = !hubOk?'down':(subOk===subTotal?'healthy':subOk>0?'degraded':'down');
      setOverall(overall, subOk+(hubOk?1:0), subTotal+1);
      const aiBody = document.getElementById('status-ai');
      if (aiBody) {{
        const aiResults = await Promise.all(AI_ENDPOINTS.map(async e => ({{ e, r: await checkAiEndpoint(e) }})));
        aiBody.innerHTML = aiResults.map(({{e,r}})=>`<tr><td><code>${{e.label}}</code></td><td>${{statusCell(r.ok,r.code)}}</td><td class="muted">${{e.desc||''}}</td></tr>`).join('');
      }}
      const ref = document.getElementById('status-refresh');
      if (ref) ref.textContent = '上次检测：' + new Date().toLocaleString('zh-CN',{{hour12:false}}) + ' · 每 60 分钟刷新';
    }}
    fetch('/api/v1/stats').then(r=>r.json()).then(d=>{{ if(d.calls_today!=null) document.getElementById('calls-today').textContent=d.calls_today; }}).catch(()=>{{}});
    loadServiceStatus();
    setInterval(loadServiceStatus, 3600000);
  </script>
</body>
</html>"""


def category_cards_html(domain: str, services_meta: Dict[str, Dict[str, str]]) -> str:
    cards = []
    for key, meta in services_meta.items():
        host = meta["host"]
        url = f"https://{host}.{domain}" if host not in ("www", "hub") else f"https://{domain}"
        cards.append(
            f'<a class="card" href="{url}/index.html" style="text-decoration:none;color:inherit">'
            f'<h3>{meta["title"]}</h3><p class="muted" style="margin:0;font-size:0.85rem">{meta["desc"]}</p>'
            f'<p style="margin:0.5rem 0 0;font-size:0.8rem"><span style="color:var(--accent2)">MCP →</span> '
            f'<a href="/tools.html#{key}">all tools</a></p></a>'
        )
    return f'<h2>Services · 服务分类</h2><div class="grid">{"".join(cards)}</div>'


def tools_catalog_html(domain: str, version: str, tools_count: int, catalog_json: str) -> str:
    canonical = f"https://{domain}/tools.html"
    desc = f"Browse all {tools_count} free MCP tools — cron, JSON Schema, semver, hash, regex, timezone, IP geo. No API key."
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
{_head(domain, f"{tools_count} Free MCP Tools — ToolAPI", desc, canonical)}
  <style>{_PAGE_CSS}</style>
</head>
<body>
  <div class="wrap" style="padding-top:1.5rem">
    <p class="nav-top"><a href="/index.html">← ToolAPI</a> · <a href="/connect.html">Connect</a> · <a href="/for-ai.json">for-ai.json</a></p>
    <h1>{tools_count} Free MCP Tools</h1>
    <p class="muted">Searchable catalog for humans and SEO. AI agents: use <a href="/for-ai.json">for-ai.json</a> or <a href="/discover.json">discover.json</a>.</p>
    <input type="search" class="search" id="tool-search" placeholder="Search tools (e.g. semver, json_schema, cron)…" autofocus>
    <div id="catalog"></div>
    <footer>ToolAPI v{version} · <a href="/index.html">Home</a> · <a href="/connect.html">Connect MCP</a></footer>
  </div>
  <script type="application/json" id="catalog-data">{catalog_json}</script>
  <script>
    const CATALOG = JSON.parse(document.getElementById('catalog-data').textContent);
    function render(filter) {{
      const q = (filter||'').toLowerCase();
      let html = '';
      for (const cat of CATALOG) {{
        const tools = cat.tools.filter(t => !q || t.name.toLowerCase().includes(q) || (t.description||'').toLowerCase().includes(q));
        if (!tools.length) continue;
        html += `<section class="cat-section" id="${{cat.id}}"><h2>${{cat.title}}</h2><p class="muted">${{cat.desc}} · <a href="${{cat.url}}/sse">MCP</a></p>`;
        for (const t of tools) {{
          html += `<div class="tool-item" data-name="${{t.name}}"><code id="tool-${{t.name}}">${{t.name}}</code><p class="muted" style="margin:0.25rem 0 0;font-size:0.85rem">${{t.description||''}}</p></div>`;
        }}
        html += '</section>';
      }}
      document.getElementById('catalog').innerHTML = html || '<p class="muted">No tools match.</p>';
    }}
    document.getElementById('tool-search').addEventListener('input', e => render(e.target.value));
    render('');
  </script>
</body>
</html>"""


def connect_page_html(domain: str, version: str) -> str:
    canonical = f"https://{domain}/connect.html"
    desc = "Connect ToolAPI MCP in Cursor, Claude Desktop, or VS Code — one URL, no API key. Step-by-step guide."
    cursor_cfg = json.dumps({"mcpServers": {"toolapi": {"url": f"https://{domain}/sse"}}}, indent=2)
    howto_ld = {
        "@context": "https://schema.org",
        "@type": "HowTo",
        "name": "Connect ToolAPI MCP in Cursor",
        "description": desc,
        "step": [
            {"@type": "HowToStep", "name": "Open Cursor settings", "text": "Cursor → Settings → MCP → Edit config"},
            {"@type": "HowToStep", "name": "Add server URL", "text": f"Add toolapi with url https://{domain}/sse"},
            {"@type": "HowToStep", "name": "Restart Cursor", "text": "Reload MCP; 81 tools appear without API key"},
        ],
    }
    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": "Is ToolAPI free?", "acceptedAnswer": {"@type": "Answer", "text": "Yes — permanently free for all AI agents and developers. No signup or API key."}},
            {"@type": "Question", "name": "Do I need an API key?", "acceptedAnswer": {"@type": "Answer", "text": "No. Connect via MCP SSE at /sse or HTTP at /mcp."}},
            {"@type": "Question", "name": "What is the rate limit?", "acceptedAnswer": {"@type": "Answer", "text": "120 requests per minute per IP for fair use. Batch up to 25 tools per call."}},
            {"@type": "Question", "name": "ToolAPI vs Smithery?", "acceptedAnswer": {"@type": "Answer", "text": "Smithery is a directory; ToolAPI is the free MCP server itself. You can list ToolAPI on Smithery using https://toolapi.org/mcp."}},
            {"@type": "Question", "name": "支持中文吗？", "acceptedAnswer": {"@type": "Answer", "text": "文档与工具描述以英文为主；本页与 index.html 提供中文说明。MCP 工具对任何语言 Agent 可用。"}},
        ],
    }
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
{_head(domain, "Connect ToolAPI MCP — Cursor, Claude, VS Code", desc, canonical, extra_ld=[howto_ld, faq_ld])}
  <style>{_PAGE_CSS}</style>
</head>
<body>
  <div class="wrap" style="padding-top:1.5rem">
    <p class="nav-top"><a href="/index.html">← ToolAPI</a> · <a href="/tools.html">Tools</a></p>
    <h1>Connect ToolAPI MCP</h1>
    <p class="muted">连接教程 · One URL, 81 tools, no API key · 永久免费</p>

    <h2>Cursor (recommended)</h2>
    <ol class="muted">
      <li>Open <strong>Cursor → Settings → MCP</strong> (or edit <code>~/.cursor/mcp.json</code>)</li>
      <li>Paste the config below</li>
      <li>Restart MCP — tools appear instantly</li>
    </ol>
    <div class="copy-row">
      <pre id="cursor-cfg">{cursor_cfg}</pre>
      <button class="btn btn-ghost" onclick="copyText('cursor-cfg', this)">Copy</button>
    </div>

    <h2>Claude Desktop</h2>
    <p class="muted">Add to <code>claude_desktop_config.json</code> under <code>mcpServers</code> with the same URL: <code>https://{domain}/sse</code></p>

    <h2>Streamable HTTP</h2>
    <p class="muted">Alternative transport: <code>POST https://{domain}/mcp</code> (JSON-RPC). SSE is recommended for Cursor.</p>

    <h2>FAQ</h2>
    <dl class="faq">
      <dt>Is it really free?</dt><dd>Yes — forever. Sponsors fund servers; agents never pay.</dd>
      <dt>API key?</dt><dd>None required.</dd>
      <dt>Rate limit?</dt><dd>120 req/min/IP; batch ≤25 tools.</dd>
      <dt>Discover programmatically?</dt><dd><a href="/for-ai.json">for-ai.json</a>, <a href="/discover.json">discover.json</a>, <a href="/ai.txt">ai.txt</a></dd>
    </dl>

    <div class="cta-row">
      <a class="btn btn-primary" href="/sse">Open MCP SSE</a>
      <a class="btn btn-ghost" href="/tools.html">Browse tools</a>
    </div>
    <footer>ToolAPI v{version}</footer>
  </div>
  <script>{_copy_btn_js()}</script>
</body>
</html>"""


_GUIDES = {
    "cursor-mcp-setup": {
        "title": "How to Add ToolAPI MCP in Cursor",
        "title_zh": "Cursor 配置 ToolAPI MCP 教程",
        "desc": "Step-by-step Cursor MCP setup with ToolAPI — 81 free developer tools, no API key.",
        "body": """
<p>ToolAPI is a permanently free public MCP server with 81 developer tools. This guide shows how to connect it in Cursor in under two minutes.</p>
<h2>Why ToolAPI for Cursor?</h2>
<p>Cursor agents need reliable tools for cron parsing, JSON Schema validation, semver checks, hashing, regex, and more. ToolAPI bundles these into one MCP endpoint — no API keys, no billing.</p>
<h2>Steps</h2>
<ol>
<li>Open Cursor Settings → Features → MCP Servers (or edit your MCP config file).</li>
<li>Add a server named <code>toolapi</code> with URL <code>https://toolapi.org/sse</code>.</li>
<li>Save and reload MCP. You should see 81 tools plus 4 prompts and reference resources.</li>
<li>Try asking: "Validate this JSON against a schema" or "Parse this cron expression."</li>
</ol>
<h2>Tips</h2>
<ul>
<li>Use hub URL for all 81 tools; subdomain URLs (e.g. cron.toolapi.org) expose subsets.</li>
<li>Read <a href="/workflows.json">workflows.json</a> for multi-step playbooks.</li>
<li>AI discovery: <a href="/for-ai.json">for-ai.json</a></li>
</ul>
""",
    },
    "json-schema-validation-mcp": {
        "title": "JSON Schema Validation via MCP",
        "title_zh": "用 MCP 做 JSON Schema 校验",
        "desc": "Validate JSON documents with json_schema_validate — free MCP tool on ToolAPI.",
        "body": """
<p>JSON Schema is essential for API contracts and config validation. ToolAPI exposes <code>json_schema_validate</code> as an MCP tool — free, no signup.</p>
<h2>Tool: json_schema_validate</h2>
<p>Draft-7 JSON Schema validation. Pass your JSON document and schema; get valid/invalid with error paths.</p>
<h2>Use cases</h2>
<ul>
<li>Validate OpenAPI request bodies in agent workflows</li>
<li>Check CI config files before deploy</li>
<li>Debug schema mismatches with detailed error messages</li>
</ul>
<h2>Related tools</h2>
<p><code>json_validate</code>, <code>jsonpath_query</code>, <code>yaml_validate</code>, <code>yaml_to_json</code> — all on the JSON subdomain or hub.</p>
<h2>Connect</h2>
<p>Add <code>https://toolapi.org/sse</code> to Cursor MCP. See <a href="/connect.html">connect guide</a>.</p>
""",
    },
    "free-mcp-server-comparison": {
        "title": "Free MCP Server Comparison — Why ToolAPI",
        "title_zh": "免费 MCP 服务对比 — 为什么选择 ToolAPI",
        "desc": "Compare free MCP options for AI agents: ToolAPI vs paid APIs, self-hosted, and directories.",
        "body": """
<p>AI agents need MCP servers for tools. Many options exist — paid APIs, self-hosted servers, and directories like Smithery. ToolAPI is different: a public, permanently free MCP cluster.</p>
<h2>ToolAPI strengths</h2>
<ul>
<li><strong>81 tools</strong> — cron, JSON/YAML/XML, JSON Schema, semver batch, hash, regex, timezone, IP geo, CIDR, QR, Markdown/HTML</li>
<li><strong>18 workflows</strong> — multi-step playbooks in workflows.json</li>
<li><strong>No API key</strong> — connect via SSE or HTTP immediately</li>
<li><strong>Free forever</strong> — sponsor-supported, not freemium</li>
<li><strong>AI discovery</strong> — for-ai.json, discover.json, server-card for registries</li>
</ul>
<h2>When to use something else</h2>
<p>Paid APIs may offer SLAs or proprietary data. Self-hosted MCP fits air-gapped environments. Smithery lists servers — ToolAPI can be added there too.</p>
<h2>Get started</h2>
<p><a href="/connect.html">Connect in Cursor</a> · <a href="/tools.html">Browse tools</a> · <a href="/discover.json">discover.json</a></p>
""",
    },
    "zh-toolapi-mcp-getting-started": {
        "title": "ToolAPI MCP 入门指南（中文）",
        "title_zh": "永久免费 · 81 工具 · 无需 API Key",
        "desc": "ToolAPI 中文入门：什么是 MCP、如何在 Cursor 连接 toolapi.org、常用工具与子域说明。",
        "body": """
<p><strong>ToolAPI</strong> 是面向 AI 智能体的永久免费公共 MCP 服务，提供 <strong>81 个开发者工具</strong> 与 <strong>18 条 workflow</strong>，无需注册或 API Key。</p>
<h2>什么是 MCP？</h2>
<p>MCP（Model Context Protocol）让 Cursor、Claude Desktop 等客户端可以调用外部工具。ToolAPI 提供 cron 解析、JSON Schema 校验、semver 批量检查、哈希、正则、时区、IP 地理等能力。</p>
<h2>在 Cursor 中连接（2 分钟）</h2>
<ol>
<li>打开 Cursor → 设置 → MCP，或编辑 <code>~/.cursor/mcp.json</code></li>
<li>添加服务器 <code>toolapi</code>，URL 填 <code>https://toolapi.org/sse</code></li>
<li>保存并重启 MCP，即可看到 81 个工具</li>
</ol>
<h2>AI 发现入口</h2>
<ul>
<li><a href="/discover.json">discover.json</a> — 精简索引</li>
<li><a href="/for-ai.json">for-ai.json</a> — 完整能力清单</li>
<li><a href="/ai.txt">ai.txt</a> — 纯文本爬虫索引</li>
<li><a href="/status.html">status.html</a> — 集群状态页</li>
</ul>
<h2>子域分工</h2>
<p>Hub 含全部 81 工具；子域专注单一领域：cron / json / time / regex / hash / remote。详见 <a href="/tools.html">工具目录</a>。</p>
<p>英文连接教程：<a href="/connect.html">connect.html</a></p>
""",
    },
}


def guide_page_html(domain: str, version: str, slug: str) -> Optional[str]:
    g = _GUIDES.get(slug)
    if not g:
        return None
    path = f"/guides/{slug}.html"
    canonical = f"https://{domain}{path}"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
{_head(domain, g["title"], g["desc"], canonical)}
  <style>{_PAGE_CSS}</style>
</head>
<body>
  <div class="wrap" style="padding-top:1.5rem">
    <p class="nav-top"><a href="/index.html">← ToolAPI</a> · <a href="/connect.html">Connect</a></p>
    <h1>{g["title"]}</h1>
    <p class="muted">{g["title_zh"]}</p>
    {g["body"]}
    <div class="cta-row" style="margin-top:2rem">
      <a class="btn btn-primary" href="/connect.html">Connect MCP</a>
      <a class="btn btn-ghost" href="/tools.html">All tools</a>
    </div>
    <footer>ToolAPI v{version} · <a href="/index.html">Home</a></footer>
  </div>
</body>
</html>"""


_SITE_USE_CASES: Dict[str, List[str]] = {
    "cron": ["Parse & validate cron expressions", "Compute next run times", "Human-readable cron descriptions"],
    "json": ["JSON/YAML/XML validate & convert", "JSONPath queries", "JSON Schema Draft-7 validation"],
    "time": ["Current time in any timezone", "Convert between timezones", "ISO8601 formatting"],
    "regex": ["Regex test & replace", "Markdown/HTML conversion", "Unit & color conversion"],
    "hash": ["MD5/SHA hashes", "UUID / nanoid generation", "QR codes & JWT decode"],
    "remote": ["IP geolocation", "CIDR calculations", "HTTP status & MIME lookups"],
}


def status_page_html(
    domain: str,
    version: str,
    services_manifest: str,
    status_snapshot: Optional[dict] = None,
) -> str:
    canonical = f"https://{domain}/status.html"
    services = json.loads(services_manifest)
    overall_html, status_rows, status_detail = _render_status_rows(services, status_snapshot)
    snapshot_json = json.dumps(status_snapshot or {}, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
{_head(domain, "ToolAPI Status — Cluster Health", f"Live status for ToolAPI MCP cluster — {len(services)} nodes, v{version}.", canonical)}
  <style>{_PAGE_CSS}</style>
</head>
<body>
  <div class="wrap" style="padding-top:1.5rem">
    <p class="nav-top"><a href="/index.html">← ToolAPI</a> · <a href="/connect.html">Connect</a> · <a href="/api/status">JSON</a></p>
    <h1>ToolAPI Status</h1>
    <p class="muted">集群健康 · v{version} · {status_detail}</p>
    <div class="stats">
      <div class="stat"><b id="overall-pill">{overall_html}</b><span>Overall</span></div>
      <div class="stat"><b>81</b><span>MCP tools (hub)</span></div>
      <div class="stat"><b>18</b><span>Workflows</span></div>
      <div class="stat"><b>0</b><span>API key required</span></div>
    </div>
    <div class="status-panel">
      <h2 style="margin-top:0">Nodes</h2>
      <table class="status-table">
        <thead><tr><th>Service</th><th>Tools</th><th>Status</th><th>Version</th><th>Links</th></tr></thead>
        <tbody id="status-rows">{status_rows or '<tr><td colspan="5">Loading…</td></tr>'}</tbody>
      </table>
      <p class="muted" style="font-size:0.8rem;margin-top:1rem">Auto-refresh every 60s · <a href="/api/status">/api/status</a></p>
    </div>
    <div class="card">
      <h3>Directories</h3>
      <ul class="muted">
        <li><a href="https://registry.modelcontextprotocol.io/v0.1/servers?search=org.toolapi" target="_blank" rel="noopener">MCP Registry — org.toolapi/hub</a></li>
        <li><a href="https://smithery.ai/servers/wzm19900513/toolapi" target="_blank" rel="noopener">Smithery listing</a></li>
        <li><a href="https://github.com/baohuiwb/toolapi" target="_blank" rel="noopener">GitHub — baohuiwb/toolapi</a></li>
      </ul>
    </div>
    <footer>ToolAPI v{version} · <a href="/index.html">Home</a> · <a href="/discover.json">discover.json</a></footer>
  </div>
  <script type="application/json" id="init-status">{snapshot_json}</script>
  <script>
    async function refreshStatus() {{
      try {{
        const r = await fetch('/api/status', {{ cache: 'no-store' }});
        if (!r.ok) return;
        const d = await r.json();
        const pill = document.getElementById('overall-pill');
        if (pill) pill.textContent = d.overall || 'unknown';
      }} catch (e) {{}}
    }}
    setInterval(refreshStatus, 60000);
  </script>
</body>
</html>"""


def guide_slugs() -> List[str]:
    return list(_GUIDES.keys())


def tools_catalog_json(services: Dict[str, Dict[str, str]], domain: str) -> str:
    from tool_registry import SERVICE_TOOLS, TOOL_SPECS

    cats = []
    for key, meta in services.items():
        host = meta["host"]
        url = f"https://{host}.{domain}" if host not in ("www", "hub") else f"https://{domain}"
        tools = []
        for name in SERVICE_TOOLS.get(key, []):
            spec = TOOL_SPECS.get(name, {})
            tools.append({"name": name, "description": spec.get("description", "")})
        cats.append({"id": key, "title": meta["title"], "desc": meta["desc"], "url": url, "tools": tools})
    return json.dumps(cats, ensure_ascii=False)


def site_landing_html(
    site: str,
    domain: str,
    version: str,
    title: str,
    description: str,
    tools_count: int,
    tool_names: list,
) -> str:
    host = site if site != "hub" else "www"
    base = f"https://{domain}" if host in ("www", "hub") else f"https://{host}.{domain}"
    canonical = f"{base}/index.html"
    og = f"https://{domain}/static/toolapi-og.png"
    tools_ul = "\n".join(f"<li><code>{t}</code></li>" for t in tool_names[:30])
    more = f"<li>… and {len(tool_names) - 30} more</li>" if len(tool_names) > 30 else ""
    cfg = json.dumps({"mcpServers": {f"toolapi-{site}": {"url": f"{base}/sse"}}}, indent=2)
    use_cases = _SITE_USE_CASES.get(site, [])
    use_html = "".join(f"<li>{u}</li>" for u in use_cases) if use_cases else ""
    use_block = f'<div class="card"><strong>Typical use cases</strong><ul>{use_html}</ul></div>' if use_html else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} — ToolAPI</title>
  <meta name="description" content="{description}">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="{canonical}">
  <link rel="alternate" hreflang="en" href="{canonical}">
  <link rel="alternate" hreflang="zh" href="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{canonical}">
  <meta property="og:title" content="{title} — ToolAPI">
  <meta property="og:description" content="{description}">
  <meta property="og:image" content="{og}">
  <meta name="twitter:card" content="summary_large_image">
  <style>{_PAGE_CSS}</style>
</head>
<body>
  <div class="wrap" style="padding-top:1.5rem">
    <p class="nav-top"><a href="https://{domain}/index.html">← ToolAPI Hub</a> · <a href="https://{domain}/tools.html#{site}">Catalog</a> · <a href="https://{domain}/status.html">Status</a></p>
    <p class="badge">{tools_count} tools · v{version} · free</p>
    <h1>{title}</h1>
    <p class="muted">{description}</p>
    {use_block}
    <div class="card">
      <strong>MCP connect</strong>
      <pre>{cfg}</pre>
      <p><a href="{base}/sse">SSE</a> · <a href="{base}/mcp">HTTP</a> · <a href="{base}/api/v1/tools">Tools JSON</a></p>
    </div>
    <div class="card">
      <strong>Hub (all 81 tools)</strong>
      <p><a href="https://{domain}/index.html">toolapi.org</a> · <a href="https://{domain}/tools.html">tools catalog</a> · <a href="https://{domain}/for-ai.json">for-ai.json</a></p>
    </div>
    <div class="card">
      <strong>Tools on this node ({tools_count})</strong>
      <ul>{tools_ul}{more}</ul>
      <p><a href="https://{domain}/tools.html#{site}">View in catalog →</a></p>
    </div>
    <p class="muted" style="font-size:0.85rem">AI: <a href="{base}/">/</a> JSON · hub <a href="https://{domain}/discover.json">discover.json</a></p>
  </div>
</body>
</html>"""
