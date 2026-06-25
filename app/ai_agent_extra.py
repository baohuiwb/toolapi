"""Creative tools for AI agents — text extract, random, semver ranges, cron match."""
import json
import random
import re
import textwrap
from typing import Any, Dict, List, Optional, Set, Tuple

from croniter import croniter
from datetime import datetime

from dev_tools_extra import _parse_semver


URL_RE = re.compile(r"https?://[^\s<>\"']+|www\.[^\s<>\"']+")
EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")
EMAIL_VALIDATE_RE = re.compile(r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$")


def extract_urls(text: str) -> Dict[str, Any]:
    found = URL_RE.findall(text)
    return {"count": len(found), "urls": found}


def extract_emails(text: str) -> Dict[str, Any]:
    found = EMAIL_RE.findall(text)
    return {"count": len(found), "emails": found}


def email_validate(email: str) -> Dict[str, Any]:
    e = email.strip()
    ok = bool(EMAIL_VALIDATE_RE.match(e))
    return {"email": e, "valid": ok}


def random_int(min_val: int, max_val: int, seed: Optional[int] = None) -> Dict[str, Any]:
    if min_val > max_val:
        raise ValueError("min must be <= max")
    rng = random.Random(seed)
    return {"value": rng.randint(min_val, max_val), "min": min_val, "max": max_val}


def random_string(
    length: int = 16,
    charset: str = "alphanumeric",
    seed: Optional[int] = None,
) -> Dict[str, Any]:
    if length < 1 or length > 256:
        raise ValueError("length 1-256")
    pools = {
        "alphanumeric": "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
        "hex": "0123456789abcdef",
        "base64": "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789+/",
    }
    pool = pools.get(charset, charset)
    if not pool:
        raise ValueError("charset must be alphanumeric, hex, base64, or custom string")
    rng = random.Random(seed)
    return {"value": "".join(rng.choice(pool) for _ in range(length)), "length": length}


def text_wrap(text: str, width: int = 80) -> Dict[str, str]:
    if width < 10:
        raise ValueError("width >= 10")
    return {"text": textwrap.fill(text, width=width)}


def list_unique(items: List[Any]) -> Dict[str, Any]:
    seen: Set[str] = set()
    out: List[Any] = []
    for item in items:
        key = json.dumps(item, sort_keys=True, default=str)
        if key not in seen:
            seen.add(key)
            out.append(item)
    return {"count": len(out), "items": out}


def json_sort_keys(text: str) -> Any:
    data = json.loads(text)

    def sort_obj(obj: Any) -> Any:
        if isinstance(obj, dict):
            return {k: sort_obj(obj[k]) for k in sorted(obj.keys())}
        if isinstance(obj, list):
            return [sort_obj(x) for x in obj]
        return obj

    return sort_obj(data)


def json_type_summary(text: str) -> Dict[str, Any]:
    data = json.loads(text)
    summary: Dict[str, int] = {}

    def walk(obj: Any, path: str = "") -> None:
        t = type(obj).__name__
        if obj is None:
            t = "null"
        summary[t] = summary.get(t, 0) + 1
        if isinstance(obj, dict):
            for k, v in obj.items():
                walk(v, f"{path}.{k}" if path else k)
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                walk(v, f"{path}[{i}]")

    walk(data)
    return {"root_type": type(data).__name__, "type_counts": summary}


def hash_compare(a: str, b: str) -> Dict[str, Any]:
    na, nb = a.strip().lower(), b.strip().lower()
    return {"match": na == nb, "a": a, "b": b}


def template_fill(template: str, variables: Dict[str, Any]) -> Dict[str, str]:
    out = template
    for key, val in variables.items():
        out = out.replace("{{" + key + "}}", str(val))
    remaining = re.findall(r"\{\{(\w+)\}\}", out)
    return {"text": out, "missing": remaining}


def semver_satisfies(version: str, range_expr: str) -> Dict[str, Any]:
    """Basic npm-style semver range check (^ ~ >= <= > < exact)."""
    ver = version.strip()
    ranges = [r.strip() for r in range_expr.split("||")]
    for r in ranges:
        if _version_in_range(ver, r):
            return {"version": ver, "range": range_expr, "satisfies": True, "matched": r}
    return {"version": ver, "range": range_expr, "satisfies": False}


def semver_satisfies_batch(checks: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Batch semver range checks — ideal for dependency audits."""
    if not checks:
        raise ValueError("checks array required: [{version, range, id?}, ...]")
    if len(checks) > 50:
        raise ValueError("maximum 50 checks per call")
    results: List[Dict[str, Any]] = []
    for i, c in enumerate(checks):
        label = c.get("id", str(i))
        version = c.get("version", "")
        range_expr = c.get("range", "")
        try:
            r = semver_satisfies(version, range_expr)
            results.append({"id": label, "index": i, **r})
        except ValueError as e:
            results.append({
                "id": label,
                "index": i,
                "version": version,
                "range": range_expr,
                "satisfies": False,
                "error": str(e),
            })
    ok_rows = [r for r in results if r.get("satisfies") and "error" not in r]
    return {
        "count": len(results),
        "passed": len(ok_rows),
        "all_satisfy": len(ok_rows) == len(results) and len(results) > 0,
        "results": results,
    }


def _version_in_range(version: str, range_str: str) -> bool:
    r = range_str.strip()
    if r.startswith("^"):
        base = _parse_semver(r[1:])
        v = _parse_semver(version)
        if v[0] != base[0]:
            return False
        return _cmp_ver(v, base) >= 0
    if r.startswith("~"):
        base = _parse_semver(r[1:])
        v = _parse_semver(version)
        if v[0] != base[0] or v[1] != base[1]:
            return False
        return _cmp_ver(v, base) >= 0
    if r.startswith(">="):
        return _cmp_ver(_parse_semver(version), _parse_semver(r[2:])) >= 0
    if r.startswith("<="):
        return _cmp_ver(_parse_semver(version), _parse_semver(r[2:])) <= 0
    if r.startswith(">") and not r.startswith(">="):
        return _cmp_ver(_parse_semver(version), _parse_semver(r[1:])) > 0
    if r.startswith("<") and not r.startswith("<="):
        return _cmp_ver(_parse_semver(version), _parse_semver(r[1:])) < 0
    if " - " in r:
        lo, hi = r.split(" - ", 1)
        v = _parse_semver(version)
        return _cmp_ver(v, _parse_semver(lo)) >= 0 and _cmp_ver(v, _parse_semver(hi)) <= 0
    return _cmp_ver(_parse_semver(version), _parse_semver(r)) == 0


def _cmp_ver(a: Tuple, b: Tuple) -> int:
    for i in range(3):
        if a[i] < b[i]:
            return -1
        if a[i] > b[i]:
            return 1
    if a[3] is None and b[3] is None:
        return 0
    if a[3] is None:
        return 1
    if b[3] is None:
        return -1
    return 0 if a[3] == b[3] else (-1 if a[3] < b[3] else 1)


def cron_matches(expr: str, at_time: str, timezone: str = "UTC") -> Dict[str, Any]:
    import pytz

    tz = pytz.timezone(timezone)
    try:
        dt = datetime.fromisoformat(at_time.replace("Z", "+00:00"))
    except ValueError:
        raise ValueError("at_time must be ISO-8601")
    if dt.tzinfo is None:
        dt = tz.localize(dt)
    else:
        dt = dt.astimezone(tz)
    matched = croniter.match(expr.strip(), dt)
    return {"expr": expr, "at": at_time, "timezone": timezone, "matches": bool(matched)}
