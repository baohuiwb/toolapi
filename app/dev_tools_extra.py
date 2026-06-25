"""Additional developer tools — semver compare, JSON merge/flatten, env parse, etc."""
import json
import os
import random
import re
from typing import Any, Dict, List, Optional, Tuple, Union


def _parse_semver(version: str) -> Tuple[int, int, int, Optional[str], Optional[str]]:
    m = re.match(r"^(\d+)\.(\d+)\.(\d+)(?:-([\w.]+))?(?:\+([\w.]+))?$", version.strip())
    if not m:
        raise ValueError(f"Invalid semver: {version}")
    return (
        int(m.group(1)),
        int(m.group(2)),
        int(m.group(3)),
        m.group(4),
        m.group(5),
    )


def semver_compare(a: str, b: str) -> Dict[str, Any]:
    pa = _parse_semver(a)
    pb = _parse_semver(b)
    for i in range(3):
        if pa[i] < pb[i]:
            return {"a": a, "b": b, "result": "less", "ordering": -1}
        if pa[i] > pb[i]:
            return {"a": a, "b": b, "result": "greater", "ordering": 1}
    if pa[3] is None and pb[3] is None:
        return {"a": a, "b": b, "result": "equal", "ordering": 0}
    if pa[3] is None:
        return {"a": a, "b": b, "result": "greater", "ordering": 1, "note": "a is release, b is prerelease"}
    if pb[3] is None:
        return {"a": a, "b": b, "result": "less", "ordering": -1, "note": "b is release, a is prerelease"}
    if pa[3] == pb[3]:
        return {"a": a, "b": b, "result": "equal", "ordering": 0}
    return {
        "a": a,
        "b": b,
        "result": "less" if pa[3] < pb[3] else "greater",
        "ordering": -1 if pa[3] < pb[3] else 1,
        "note": "prerelease string comparison",
    }


def _deep_merge(base: dict, overlay: dict) -> dict:
    out = dict(base)
    for k, v in overlay.items():
        if k in out and isinstance(out[k], dict) and isinstance(v, dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def json_merge(text_a: str, text_b: str) -> Dict[str, Any]:
    a = json.loads(text_a)
    b = json.loads(text_b)
    if not isinstance(a, dict) or not isinstance(b, dict):
        raise ValueError("Both inputs must be JSON objects")
    return _deep_merge(a, b)


def _flatten(obj: Any, prefix: str = "", sep: str = ".") -> Dict[str, Any]:
    items: Dict[str, Any] = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            key = f"{prefix}{sep}{k}" if prefix else k
            items.update(_flatten(v, key, sep))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            key = f"{prefix}{sep}{i}" if prefix else str(i)
            items.update(_flatten(v, key, sep))
    else:
        items[prefix] = obj
    return items


def json_flatten(text: str, separator: str = ".") -> Dict[str, Any]:
    data = json.loads(text)
    return _flatten(data, "", separator)


def pick_choice(items: List[Any], seed: Optional[int] = None) -> Dict[str, Any]:
    if not items:
        raise ValueError("items list is empty")
    rng = random.Random(seed)
    idx = rng.randrange(len(items))
    return {"index": idx, "value": items[idx], "count": len(items)}


def env_parse(text: str) -> Dict[str, Any]:
    variables: Dict[str, str] = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].strip()
        if "=" not in line:
            continue
        key, _, val = line.partition("=")
        key = key.strip()
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
            val = val[1:-1]
        variables[key] = val
    return {"count": len(variables), "variables": variables}


def string_truncate(text: str, max_length: int = 80, ellipsis: str = "...") -> Dict[str, Any]:
    if max_length < 1:
        raise ValueError("max_length must be >= 1")
    if len(text) <= max_length:
        return {"text": text, "truncated": False, "original_length": len(text)}
    cut = max_length - len(ellipsis)
    if cut < 0:
        cut = 0
    return {
        "text": text[:cut] + ellipsis,
        "truncated": True,
        "original_length": len(text),
    }


def base64url_encode(text: str) -> Dict[str, str]:
    import base64
    raw = text.encode("utf-8")
    enc = base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")
    return {"encoded": enc, "algorithm": "base64url"}


def base64url_decode(encoded: str) -> Dict[str, str]:
    import base64
    s = encoded.strip()
    s += "=" * (-len(s) % 4)
    try:
        raw = base64.urlsafe_b64decode(s)
    except Exception as e:
        raise ValueError(f"Invalid base64url: {e}") from e
    return {"decoded": raw.decode("utf-8", errors="replace")}


def json_pretty_diff(text_a: str, text_b: str) -> Dict[str, Any]:
    a = json.loads(text_a)
    b = json.loads(text_b)
    sa = json.dumps(a, indent=2, ensure_ascii=False, sort_keys=True).splitlines()
    sb = json.dumps(b, indent=2, ensure_ascii=False, sort_keys=True).splitlines()
    import difflib
    diff = list(difflib.unified_diff(sa, sb, fromfile="a", tofile="b", lineterm=""))
    return {
        "equal": a == b,
        "diff": "\n".join(diff) if diff else "(no differences)",
        "lines_changed": len([l for l in diff if l.startswith("+") or l.startswith("-")]),
    }
