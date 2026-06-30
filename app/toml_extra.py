"""TOML validate and JSON conversion."""
import json
from typing import Any, Dict

import tomli
import tomli_w


def toml_validate(text: str) -> Dict[str, Any]:
    try:
        data = tomli.loads(text)
        return {"valid": True, "parsed": data}
    except tomli.TOMLDecodeError as e:
        return {"valid": False, "error": str(e)}


def toml_to_json(text: str) -> Any:
    data = tomli.loads(text)
    return json.loads(json.dumps(data, default=str))


def json_to_toml(text: str) -> str:
    obj = json.loads(text)
    if not isinstance(obj, dict):
        raise ValueError("JSON root must be an object for TOML output")
    return tomli_w.dumps(obj)
