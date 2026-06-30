"""Fair-use gateway — free forever, anti-abuse only."""
import json
import os
import threading
import time
from collections import defaultdict
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

DATA_DIR = Path(os.environ.get("TOOLAPI_DATA", "/opt/toolapi/data"))
ANALYTICS_FILE = DATA_DIR / "analytics.json"
CALL_LOG_FILE = DATA_DIR / "call_log.json"
CALL_LOG_MAX = int(os.environ.get("CALL_LOG_MAX", "200"))

RATE_LIMIT_RPM = int(os.environ.get("RATE_LIMIT_RPM", "120"))
BATCH_MAX = int(os.environ.get("BATCH_MAX", "25"))

_lock = threading.Lock()
_windows: Dict[str, list] = defaultdict(list)
_analytics: Dict[str, Any] = {
    "total_calls": 0,
    "calls_today": 0,
    "day": "",
    "by_tool": {},
}
_call_log: Dict[str, Any] = {"day": "", "entries": []}


def _today() -> str:
    return date.today().isoformat()


def _ensure_data_dir() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def _load_analytics() -> None:
    global _analytics
    if not ANALYTICS_FILE.exists():
        return
    try:
        with open(ANALYTICS_FILE, encoding="utf-8") as f:
            _analytics = json.load(f)
    except (json.JSONDecodeError, OSError):
        pass
    if _analytics.get("day") != _today():
        _analytics["calls_today"] = 0
        _analytics["day"] = _today()


def _save_analytics() -> None:
    _ensure_data_dir()
    tmp = ANALYTICS_FILE.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(_analytics, f, ensure_ascii=False)
    tmp.replace(ANALYTICS_FILE)


def _load_call_log() -> None:
    global _call_log
    if not CALL_LOG_FILE.exists():
        _call_log = {"day": _today(), "entries": []}
        return
    try:
        with open(CALL_LOG_FILE, encoding="utf-8") as f:
            _call_log = json.load(f)
    except (json.JSONDecodeError, OSError):
        _call_log = {"day": _today(), "entries": []}
    if _call_log.get("day") != _today():
        _call_log = {"day": _today(), "entries": []}


def _save_call_log() -> None:
    _ensure_data_dir()
    tmp = CALL_LOG_FILE.with_suffix(".logtmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(_call_log, f, ensure_ascii=False)
    tmp.replace(CALL_LOG_FILE)


def init_gateway() -> None:
    global _analytics, _call_log
    _load_analytics()
    _load_call_log()
    if _analytics.get("day") != _today():
        with _lock:
            _analytics["calls_today"] = 0
            _analytics["day"] = _today()
            _save_analytics()
    if _call_log.get("day") != _today():
        with _lock:
            _call_log = {"day": _today(), "entries": []}
            _save_call_log()


def resolve_client_ip(headers: Dict[str, str], direct_ip: str) -> Dict[str, str]:
    """Best-effort real client IP behind Cloudflare / reverse proxy."""
    cf = (headers.get("cf-connecting-ip") or "").strip()
    xff = (headers.get("x-forwarded-for") or "").strip()
    xri = (headers.get("x-real-ip") or "").strip()
    client = cf or (xff.split(",")[0].strip() if xff else "") or xri or direct_ip
    return {
        "client_ip": client,
        "direct_ip": direct_ip,
        "cf_connecting_ip": cf,
        "x_forwarded_for": xff[:240] if xff else "",
        "x_real_ip": xri,
    }


def build_call_context(
    *,
    site: str,
    tool_name: str,
    transport: str,
    headers: Optional[Dict[str, str]] = None,
    direct_ip: str = "unknown",
    path: str = "",
    argument_keys: Optional[list] = None,
) -> Dict[str, Any]:
    hdr = headers or {}
    ips = resolve_client_ip(hdr, direct_ip)
    now = time.time()
    return {
        "ts": now,
        "at": datetime.fromtimestamp(now, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "site": site,
        "tool": tool_name,
        "transport": transport,
        "path": path,
        "host": (hdr.get("host") or "")[:128],
        "user_agent": (hdr.get("user-agent") or "")[:256],
        "referer": (hdr.get("referer") or "")[:200],
        "accept": (hdr.get("accept") or "")[:120],
        "origin": (hdr.get("origin") or "")[:128],
        "cf_ray": (hdr.get("cf-ray") or "")[:64],
        "cf_country": (hdr.get("cf-ipcountry") or "")[:8],
        "argument_keys": list(argument_keys or [])[:20],
        **ips,
    }


def record_successful_call(tool_name: str, context: Optional[Dict[str, Any]] = None) -> None:
    """Count a successful tool invocation and append to today's call log."""
    global _analytics, _call_log
    ctx = dict(context or {})
    ctx.setdefault("tool", tool_name)
    ctx.setdefault("at", datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    ctx.setdefault("ts", time.time())
    with _lock:
        if _analytics.get("day") != _today():
            _load_analytics()
            _analytics["calls_today"] = 0
            _analytics["day"] = _today()
        if _call_log.get("day") != _today():
            _load_call_log()
            _call_log = {"day": _today(), "entries": []}
        _analytics["total_calls"] = int(_analytics.get("total_calls", 0)) + 1
        _analytics["calls_today"] = int(_analytics.get("calls_today", 0)) + 1
        by_tool = _analytics.setdefault("by_tool", {})
        by_tool[tool_name] = int(by_tool.get(tool_name, 0)) + 1
        entries = _call_log.setdefault("entries", [])
        entries.append(ctx)
        if len(entries) > CALL_LOG_MAX:
            _call_log["entries"] = entries[-CALL_LOG_MAX:]
        _save_analytics()
        _save_call_log()


def rate_limit_key(client_ip: str) -> str:
    return f"ip:{client_ip}"


def check_rate_limit(limit_key: str) -> Tuple[bool, Optional[str]]:
    now = time.time()
    window_start = now - 60.0
    with _lock:
        hits = _windows[limit_key]
        hits[:] = [t for t in hits if t > window_start]
        if len(hits) >= RATE_LIMIT_RPM:
            return False, (
                f"Fair-use limit ({RATE_LIMIT_RPM} req/min per IP). "
                "ToolAPI is free — please retry in a minute. "
                "Sponsor us: https://toolapi.org/sponsors.json"
            )
        hits.append(now)
    return True, None


def gate_tool_call(
    client_ip: str,
    tool_name: str,
) -> Tuple[bool, Optional[str]]:
    ok, err = check_rate_limit(rate_limit_key(client_ip))
    if not ok:
        return False, err
    return True, None


def batch_limit() -> int:
    return BATCH_MAX


def recent_calls_today(limit: int = 50) -> list:
    global _call_log
    with _lock:
        if _call_log.get("day") != _today():
            _load_call_log()
        entries = list(_call_log.get("entries") or [])
    return list(reversed(entries[-limit:]))


def public_stats() -> Dict[str, Any]:
    global _analytics, _call_log
    with _lock:
        if _analytics.get("day") != _today():
            _load_analytics()
        top_tools = sorted(
            (_analytics.get("by_tool") or {}).items(),
            key=lambda x: x[1],
            reverse=True,
        )[:10]
        return {
            "total_calls": _analytics.get("total_calls", 0),
            "calls_today": _analytics.get("calls_today", 0),
            "calls_today_note": "successful tool invocations today (REST + MCP)",
            "day": _analytics.get("day", _today()),
            "top_tools": [{"name": n, "calls": c} for n, c in top_tools],
            "rate_limit_rpm": RATE_LIMIT_RPM,
            "batch_max": BATCH_MAX,
            "pricing": "free_forever",
            "recent_logged": len(_call_log.get("entries") or []),
        }


def admin_stats() -> Dict[str, Any]:
    out = public_stats()
    out["recent_calls"] = recent_calls_today(100)
    return out
