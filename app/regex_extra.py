"""Regex replace helper."""
import re
from typing import Any, Dict, Optional


def _regex_flags(flags: str) -> int:
    f = 0
    if "i" in flags:
        f |= re.I
    if "m" in flags:
        f |= re.M
    if "s" in flags:
        f |= re.S
    return f


def regex_replace(
    pattern: str,
    replacement: str,
    text: str,
    flags: str = "",
    count: int = 0,
    global_replace: bool = True,
) -> Dict[str, Any]:
    f = _regex_flags(flags)
    limit = 0 if global_replace else 1
    if not global_replace:
        limit = 1
    elif count > 0:
        limit = int(count)
    else:
        limit = 0

    result, n = re.subn(pattern, replacement, text, count=limit, flags=f)
    return {
        "result": result,
        "replacements": n,
        "pattern": pattern,
        "replacement": replacement,
    }
