"""Fair-use gateway — free forever, anti-abuse only."""
import json
import os
import threading
import time
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

DATA_DIR = Path(os.environ.get("TOOLAPI_DATA", "/opt/toolapi/data"))
ANALYTICS_FILE = DATA_DIR / "analytics.json"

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


def init_gateway() -> None:
    _load_analytics()
    if _analytics.get("day") != _today():
        with _lock:
            _analytics["calls_today"] = 0
            _analytics["day"] = _today()
            _save_analytics()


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


def record_call(tool_name: str) -> None:
    with _lock:
        if _analytics.get("day") != _today():
            _analytics["calls_today"] = 0
            _analytics["day"] = _today()
        _analytics["total_calls"] = int(_analytics.get("total_calls", 0)) + 1
        _analytics["calls_today"] = int(_analytics.get("calls_today", 0)) + 1
        by_tool = _analytics.setdefault("by_tool", {})
        by_tool[tool_name] = int(by_tool.get(tool_name, 0)) + 1
        if _analytics["total_calls"] % 50 == 0 or _analytics["calls_today"] % 10 == 0:
            _save_analytics()


def gate_tool_call(
    client_ip: str,
    tool_name: str,
) -> Tuple[bool, Optional[str]]:
    ok, err = check_rate_limit(rate_limit_key(client_ip))
    if not ok:
        return False, err
    record_call(tool_name)
    return True, None


def batch_limit() -> int:
    return BATCH_MAX


def public_stats() -> Dict[str, Any]:
    _load_analytics()
    top_tools = sorted(
        (_analytics.get("by_tool") or {}).items(),
        key=lambda x: x[1],
        reverse=True,
    )[:10]
    return {
        "total_calls": _analytics.get("total_calls", 0),
        "calls_today": _analytics.get("calls_today", 0),
        "day": _analytics.get("day", _today()),
        "top_tools": [{"name": n, "calls": c} for n, c in top_tools],
        "rate_limit_rpm": RATE_LIMIT_RPM,
        "batch_max": BATCH_MAX,
        "pricing": "free_forever",
    }


def admin_stats() -> Dict[str, Any]:
    return public_stats()
