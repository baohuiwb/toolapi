"""JSONPath query."""
import json
from typing import Any, Dict, List

from jsonpath_ng import parse
from jsonpath_ng.exceptions import JsonPathParserError


def jsonpath_query(text: str, path: str) -> Dict[str, Any]:
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON: {e}") from e
    try:
        expr = parse(path)
    except JsonPathParserError as e:
        raise ValueError(f"Invalid JSONPath: {e}") from e

    matches: List[Any] = []
    paths: List[str] = []
    for m in expr.find(data):
        matches.append(m.value)
        paths.append(str(m.full_path))

    return {
        "path": path,
        "count": len(matches),
        "matches": matches,
        "paths": paths,
    }
