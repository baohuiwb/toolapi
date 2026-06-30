"""Unicode normalization and User-Agent parsing."""
import re
import unicodedata
from typing import Any, Dict, Optional

_UA_BROWSER = [
    (re.compile(r"Edg/([\d.]+)"), "Edge"),
    (re.compile(r"OPR/([\d.]+)|Opera/([\d.]+)"), "Opera"),
    (re.compile(r"Chrome/([\d.]+)"), "Chrome"),
    (re.compile(r"Version/([\d.]+).*Safari"), "Safari"),
    (re.compile(r"Firefox/([\d.]+)"), "Firefox"),
    (re.compile(r"MSIE ([\d.]+)"), "Internet Explorer"),
    (re.compile(r"Trident/.*rv:([\d.]+)"), "Internet Explorer"),
]

_UA_OS = [
    (re.compile(r"Windows NT ([\d.]+)"), "Windows"),
    (re.compile(r"Mac OS X ([\d_]+)"), "macOS"),
    (re.compile(r"Android ([\d.]+)"), "Android"),
    (re.compile(r"iPhone OS ([\d_]+)"), "iOS"),
    (re.compile(r"iPad.*OS ([\d_]+)"), "iPadOS"),
    (re.compile(r"Linux"), "Linux"),
    (re.compile(r"CrOS"), "Chrome OS"),
]

_UA_BOT = re.compile(r"bot|crawl|spider|slurp|bingpreview|facebookexternalhit", re.I)


def unicode_normalize(text: str, form: str = "NFC") -> Dict[str, Any]:
    form = form.upper()
    if form not in {"NFC", "NFD", "NFKC", "NFKD"}:
        raise ValueError("form must be NFC, NFD, NFKC, or NFKD")
    normalized = unicodedata.normalize(form, text)
    return {
        "form": form,
        "original_length": len(text),
        "normalized_length": len(normalized),
        "changed": normalized != text,
        "result": normalized,
    }


def _first_match(patterns, text: str) -> Optional[Dict[str, str]]:
    for pat, name in patterns:
        m = pat.search(text)
        if m:
            ver = next((g for g in m.groups() if g), "")
            return {"name": name, "version": ver.replace("_", ".")}
    return None


def user_agent_parse(user_agent: str) -> Dict[str, Any]:
    ua = user_agent.strip()
    browser = _first_match(_UA_BROWSER, ua) or {"name": "Unknown", "version": ""}
    os_info = _first_match(_UA_OS, ua) or {"name": "Unknown", "version": ""}
    mobile = bool(re.search(r"Mobile|Android|iPhone|iPad", ua))
    bot = bool(_UA_BOT.search(ua))
    device = "bot" if bot else ("mobile" if mobile else "desktop")
    return {
        "user_agent": ua,
        "browser": browser["name"],
        "browser_version": browser["version"],
        "os": os_info["name"],
        "os_version": os_info["version"],
        "device_type": device,
        "is_bot": bot,
        "is_mobile": mobile,
    }
