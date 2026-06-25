"""JSON Schema validation (Draft 7) for AI agents."""
import json
from typing import Any, Dict, List

try:
    from jsonschema import Draft7Validator
    from jsonschema.exceptions import SchemaError
except ImportError:
    Draft7Validator = None  # type: ignore
    SchemaError = Exception  # type: ignore


def json_schema_validate(data_text: str, schema_text: str, max_errors: int = 20) -> Dict[str, Any]:
    if Draft7Validator is None:
        raise RuntimeError("jsonschema package not installed")
    try:
        data = json.loads(data_text)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON data: {e}") from e
    try:
        schema = json.loads(schema_text)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON schema: {e}") from e
    try:
        Draft7Validator.check_schema(schema)
    except SchemaError as e:
        raise ValueError(f"Invalid schema definition: {e.message}") from e

    validator = Draft7Validator(schema)
    errors = sorted(validator.iter_errors(data), key=lambda e: list(e.path))
    if not errors:
        return {"valid": True, "error_count": 0, "errors": []}

    out: List[Dict[str, Any]] = []
    for err in errors[:max_errors]:
        out.append({
            "path": list(err.path),
            "message": err.message,
            "validator": err.validator,
        })
    return {
        "valid": False,
        "error_count": len(errors),
        "errors": out,
        "truncated": len(errors) > max_errors,
    }


# Minimal embedded examples for resource + agent hints
EXAMPLE_SCHEMAS: Dict[str, Dict[str, Any]] = {
    "user": {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "type": "object",
        "required": ["id", "email"],
        "properties": {
            "id": {"type": "string"},
            "email": {"type": "string", "format": "email"},
            "name": {"type": "string"},
            "active": {"type": "boolean"},
        },
    },
    "api_error": {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "type": "object",
        "required": ["error"],
        "properties": {
            "error": {
                "type": "object",
                "required": ["code", "message"],
                "properties": {
                    "code": {"type": "string"},
                    "message": {"type": "string"},
                },
            },
        },
    },
    "paginated_list": {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "type": "object",
        "required": ["items", "total"],
        "properties": {
            "items": {"type": "array"},
            "total": {"type": "integer", "minimum": 0},
            "page": {"type": "integer", "minimum": 1},
        },
    },
}
