"""Pre-computed discovery manifests — built once at startup."""
from typing import Any, Dict, Optional

from ai_catalog import (
    discover_json,
    for_ai_json,
    for_ai_txt,
    hub_llms_txt_enhanced,
    humans_txt,
)
from agent_catalog import agent_guide_txt, cheatsheet_json, workflows_json
from llms_full import llms_full_txt
from mcp_transport import SERVER_VERSION
from tool_registry import tool_names_for_site

_CACHE: Dict[str, Any] = {}


def warm_manifest_cache(domain: str, services: Dict[str, Dict[str, str]], site: str) -> None:
    hub_count = len(tool_names_for_site("hub"))
    if site == "hub":
        _CACHE["for_ai_json"] = for_ai_json(domain, services)
        _CACHE["for_ai_txt"] = for_ai_txt(domain, services)
        _CACHE["discover_json"] = discover_json(domain, services)
        _CACHE["humans_txt"] = humans_txt(domain, SERVER_VERSION)
        _CACHE["agent_guide_txt"] = agent_guide_txt(domain, hub_count)
        _CACHE["cheatsheet_json"] = cheatsheet_json(domain)
        _CACHE["workflows_json"] = workflows_json(domain)
        _CACHE["llms_full_txt"] = llms_full_txt(domain, services)
        _CACHE["hub_llms_txt"] = hub_llms_txt_enhanced(domain, services)
    else:
        site_count = len(tool_names_for_site(site))
        _CACHE["agent_guide_txt"] = agent_guide_txt(domain, hub_count)
        _CACHE["site_tools_count"] = site_count


def get_for_ai_json() -> Optional[Dict[str, Any]]:
    return _CACHE.get("for_ai_json")


def get_for_ai_txt() -> Optional[str]:
    return _CACHE.get("for_ai_txt")


def get_discover_json() -> Optional[Dict[str, Any]]:
    return _CACHE.get("discover_json")


def get_humans_txt() -> Optional[str]:
    return _CACHE.get("humans_txt")


def get_agent_guide_txt() -> Optional[str]:
    return _CACHE.get("agent_guide_txt")


def get_cheatsheet_json() -> Optional[Dict[str, Any]]:
    return _CACHE.get("cheatsheet_json")


def get_workflows_json() -> Optional[Dict[str, Any]]:
    return _CACHE.get("workflows_json")


def get_llms_full_txt() -> Optional[str]:
    return _CACHE.get("llms_full_txt")


def get_hub_llms_txt() -> Optional[str]:
    return _CACHE.get("hub_llms_txt")


def get_site_tools_count() -> int:
    return int(_CACHE.get("site_tools_count", 0))
