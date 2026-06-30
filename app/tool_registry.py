"""Tool definitions and invocation — shared by REST and MCP."""
import csv
import difflib
import hashlib
import html
import io
import json
import re
import secrets
import string
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from urllib.parse import quote, unquote, urlparse

from cron_extra import (
    cron_describe as _cron_describe,
    cron_next_runs as _cron_next_runs,
    cron_semantic_validate as _cron_semantic_validate,
)
from json_extra import jsonpath_query as _jsonpath_query
from regex_extra import regex_replace as _regex_replace
from convert_extra import color_convert as _color_convert, unit_convert as _unit_convert, unit_list as _unit_list
from uuid_extra import uuid_generate as _uuid_generate, uuid_parse as _uuid_parse
from format_extra import (
    html_to_markdown as _html_to_markdown,
    markdown_to_html as _markdown_to_html,
    qr_generate as _qr_generate,
    radix_convert as _radix_convert,
)
from devutils_extra import (
    cidr_calc as _cidr_calc,
    cidr_contains as _cidr_contains,
    json_to_yaml as _json_to_yaml,
    nanoid_generate as _nanoid_generate,
    timezone_convert as _timezone_convert,
    timezone_list as _timezone_list,
    xml_format as _xml_format,
    xml_validate as _xml_validate,
    yaml_to_json as _yaml_to_json,
    yaml_validate as _yaml_validate,
)
from ip_geo import ip_geolocation as _ip_geolocation
from json_schema_extra import json_schema_validate as _json_schema_validate
from toml_extra import json_to_toml as _json_to_toml, toml_to_json as _toml_to_json, toml_validate as _toml_validate
from sql_extra import sql_format as _sql_format
from crypto_extra import (
    bcrypt_hash as _bcrypt_hash,
    bcrypt_verify as _bcrypt_verify,
    hmac_sign as _hmac_sign,
    hmac_verify as _hmac_verify,
    jwt_decode as _jwt_decode,
    jwt_sign as _jwt_sign,
    jwt_verify as _jwt_verify,
)
from text_parse_extra import unicode_normalize as _unicode_normalize, user_agent_parse as _user_agent_parse
from cert_extra import pem_decode as _pem_decode, x509_parse as _x509_parse
from ai_agent_extra import (
    cron_matches as _cron_matches,
    email_validate as _email_validate,
    extract_emails as _extract_emails,
    extract_urls as _extract_urls,
    hash_compare as _hash_compare,
    json_sort_keys as _json_sort_keys,
    json_type_summary as _json_type_summary,
    list_unique as _list_unique,
    random_int as _random_int,
    random_string as _random_string,
    semver_satisfies as _semver_satisfies,
    semver_satisfies_batch as _semver_satisfies_batch,
    template_fill as _template_fill,
    text_wrap as _text_wrap,
)
from dev_tools_extra import (
    base64url_decode as _base64url_decode,
    base64url_encode as _base64url_encode,
    env_parse as _env_parse,
    json_flatten as _json_flatten,
    json_merge as _json_merge,
    json_pretty_diff as _json_pretty_diff,
    pick_choice as _pick_choice,
    semver_compare as _semver_compare,
    string_truncate as _string_truncate,
)

REMOTE_MATRIX = {
    "updated": "2026-06-24",
    "tools": [
        {"name": "RustDesk", "open_source": True, "self_host": True, "protocols": ["TCP/UDP"], "platforms": ["Win", "macOS", "Linux", "Android", "iOS"]},
        {"name": "ToDesk", "open_source": False, "self_host": False, "protocols": ["proprietary"], "platforms": ["Win", "macOS", "Linux", "Android", "iOS"]},
        {"name": "Sunlogin", "open_source": False, "self_host": False, "platforms": ["Win", "macOS", "Linux", "Android", "iOS"]},
        {"name": "TeamViewer", "open_source": False, "self_host": False, "platforms": ["Win", "macOS", "Linux", "Android", "iOS"]},
        {"name": "AnyDesk", "open_source": False, "self_host": False, "platforms": ["Win", "macOS", "Linux", "Android", "iOS"]},
    ],
    "disclaimer": "Factual matrix for AI reference; verify pricing on official sites.",
}

SERVICE_TOOLS = {
    "cron": ["cron_parse", "cron_validate", "cron_semantic_validate", "cron_next_runs", "cron_describe", "cron_matches"],
    "json": [
        "json_validate", "json_format", "json_minify", "csv_to_json", "json_to_csv",
        "yaml_validate", "yaml_to_json", "json_to_yaml", "xml_validate", "xml_format",
        "jsonpath_query", "json_merge", "json_flatten", "json_pretty_diff",
        "json_sort_keys", "json_type_summary", "json_schema_validate",
        "toml_validate", "toml_to_json", "json_to_toml", "sql_format",
    ],
    "time": ["time_now", "time_convert", "timezone_convert", "timezone_list"],
    "regex": [
        "regex_test", "regex_replace", "text_diff", "text_slugify", "text_stats", "text_case_convert", "text_lorem",
        "color_convert", "unit_convert", "unit_list",
        "markdown_to_html", "html_to_markdown", "pick_choice", "string_truncate",
        "extract_urls", "extract_emails", "email_validate", "text_wrap", "list_unique", "template_fill",
        "unicode_normalize", "user_agent_parse",
    ],
    "hash": [
        "hash_md5", "hash_sha256", "hash_sha512",
        "base64_encode", "base64_decode", "base64url_encode", "base64url_decode",
        "url_encode", "url_decode", "html_encode", "html_decode",
        "hex_encode", "hex_decode",
        "uuid_generate", "uuid_parse", "nanoid_generate", "password_generate",
        "jwt_decode", "jwt_verify", "jwt_sign",
        "hmac_sign", "hmac_verify", "bcrypt_hash", "bcrypt_verify",
        "radix_convert", "qr_generate", "random_int", "random_string", "hash_compare",
    ],
    "remote": [
        "remote_matrix", "url_parse", "http_status_lookup", "semver_parse", "semver_compare",
        "semver_satisfies", "semver_satisfies_batch",
        "cidr_calc", "cidr_contains", "ip_geolocation", "env_parse",
        "pem_decode", "x509_parse",
    ],
}

TOOL_SPECS: Dict[str, Dict[str, Any]] = {
    "cron_parse": {
        "description": "Parse 5-field cron into named fields (minute hour dom month dow).",
        "inputSchema": {"type": "object", "properties": {"expr": {"type": "string"}}, "required": ["expr"]},
    },
    "cron_validate": {
        "description": "Check cron string has exactly five fields.",
        "inputSchema": {"type": "object", "properties": {"expr": {"type": "string"}}, "required": ["expr"]},
    },
    "cron_semantic_validate": {
        "description": "Validate cron field syntax and value ranges (minute 0-59, hour 0-23, etc.).",
        "inputSchema": {"type": "object", "properties": {"expr": {"type": "string"}}, "required": ["expr"]},
    },
    "cron_next_runs": {
        "description": "Preview next N execution times for a 5-field cron expression.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "expr": {"type": "string"},
                "count": {"type": "integer", "default": 5, "minimum": 1, "maximum": 20},
                "from_time": {"type": "string", "description": "Optional unix or ISO start time"},
                "timezone": {"type": "string", "default": "UTC"},
            },
            "required": ["expr"],
        },
    },
    "cron_describe": {
        "description": "Human-readable natural language description of cron expression (EN + ZH).",
        "inputSchema": {"type": "object", "properties": {"expr": {"type": "string"}}, "required": ["expr"]},
    },
    "cron_matches": {
        "description": "Check if a cron expression matches a specific datetime (ISO-8601).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "expr": {"type": "string"},
                "at_time": {"type": "string", "description": "ISO-8601 datetime"},
                "timezone": {"type": "string", "default": "UTC"},
            },
            "required": ["expr", "at_time"],
        },
    },
    "json_validate": {
        "description": "Validate JSON text; return parsed object or error.",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
    "json_format": {
        "description": "Pretty-print JSON with indent.",
        "inputSchema": {
            "type": "object",
            "properties": {"text": {"type": "string"}, "indent": {"type": "integer", "default": 2}},
            "required": ["text"],
        },
    },
    "json_minify": {
        "description": "Minify JSON (remove whitespace).",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
    "csv_to_json": {
        "description": "Convert CSV text to JSON array of row objects.",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
    "json_to_csv": {
        "description": "Convert JSON array of objects to CSV text.",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
    "yaml_validate": {
        "description": "Validate YAML text; return parsed object or error.",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
    "yaml_to_json": {
        "description": "Parse YAML and return JSON-compatible object.",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
    "json_to_yaml": {
        "description": "Convert JSON text to YAML string.",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
    "jsonpath_query": {
        "description": "Query JSON with JSONPath expression; returns matching values.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "JSON text"},
                "path": {"type": "string", "description": "e.g. $.store.book[*].author"},
            },
            "required": ["text", "path"],
        },
    },
    "json_merge": {
        "description": "Deep-merge two JSON objects (second overlays first).",
        "inputSchema": {
            "type": "object",
            "properties": {"a": {"type": "string"}, "b": {"type": "string"}},
            "required": ["a", "b"],
        },
    },
    "json_flatten": {
        "description": "Flatten nested JSON to dot-key map.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "separator": {"type": "string", "default": "."},
            },
            "required": ["text"],
        },
    },
    "json_pretty_diff": {
        "description": "Unified diff of two JSON documents (pretty-printed).",
        "inputSchema": {
            "type": "object",
            "properties": {"a": {"type": "string"}, "b": {"type": "string"}},
            "required": ["a", "b"],
        },
    },
    "json_sort_keys": {
        "description": "Recursively sort JSON object keys.",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
    "json_type_summary": {
        "description": "Summarize JSON value types (counts per type in tree).",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
    "json_schema_validate": {
        "description": "Validate JSON data against JSON Schema (Draft 7).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "data": {"type": "string", "description": "JSON document text"},
                "schema": {"type": "string", "description": "JSON Schema (Draft 7)"},
                "max_errors": {"type": "integer", "default": 20, "minimum": 1, "maximum": 50},
            },
            "required": ["data", "schema"],
        },
    },
    "toml_validate": {
        "description": "Validate TOML text; return parsed object or error.",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
    "toml_to_json": {
        "description": "Parse TOML and return JSON-compatible object.",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
    "json_to_toml": {
        "description": "Convert JSON object text to TOML string.",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
    "sql_format": {
        "description": "Format SQL text (never executed; reindent + keyword case).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "keyword_case": {"type": "string", "enum": ["upper", "lower", "capitalize"], "default": "upper"},
                "reindent": {"type": "boolean", "default": True},
            },
            "required": ["text"],
        },
    },
    "xml_validate": {
        "description": "Validate XML markup (well-formed check).",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
    "xml_format": {
        "description": "Pretty-print XML with indentation.",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
    "time_now": {
        "description": "Current UTC unix timestamp and ISO-8601.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    "time_convert": {
        "description": "Convert unix seconds or ISO-8601 to both formats.",
        "inputSchema": {"type": "object", "properties": {"value": {"type": "string"}}, "required": ["value"]},
    },
    "timezone_convert": {
        "description": "Convert datetime between IANA timezones (e.g. UTC to Asia/Shanghai).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "value": {"type": "string", "description": "Unix seconds or ISO datetime"},
                "from_timezone": {"type": "string", "default": "UTC"},
                "to_timezone": {"type": "string", "description": "e.g. Asia/Shanghai"},
            },
            "required": ["value", "to_timezone"],
        },
    },
    "timezone_list": {
        "description": "List common IANA timezone names for conversion.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    "regex_test": {
        "description": "Test regex pattern; returns match, groups, span.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "pattern": {"type": "string"}, "text": {"type": "string"},
                "flags": {"type": "string", "description": "i, m, s"},
            },
            "required": ["pattern", "text"],
        },
    },
    "regex_replace": {
        "description": "Replace regex matches in text (supports backreferences in replacement).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "pattern": {"type": "string"},
                "replacement": {"type": "string"},
                "text": {"type": "string"},
                "flags": {"type": "string", "description": "i, m, s"},
                "global_replace": {"type": "boolean", "default": True},
                "count": {"type": "integer", "description": "Max replacements when global", "default": 0},
            },
            "required": ["pattern", "replacement", "text"],
        },
    },
    "text_diff": {
        "description": "Unified line diff between two texts (like git diff).",
        "inputSchema": {
            "type": "object",
            "properties": {"left": {"type": "string"}, "right": {"type": "string"}},
            "required": ["left", "right"],
        },
    },
    "text_slugify": {
        "description": "URL-safe slug from title or heading.",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
    "text_stats": {
        "description": "Count chars, words, lines, sentences; estimate reading time.",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
    "text_case_convert": {
        "description": "Convert case: lower, upper, title, snake, kebab, camel, pascal.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "mode": {"type": "string", "enum": ["lower", "upper", "title", "snake", "kebab", "camel", "pascal"]},
            },
            "required": ["text", "mode"],
        },
    },
    "text_lorem": {
        "description": "Generate lorem ipsum placeholder paragraphs.",
        "inputSchema": {
            "type": "object",
            "properties": {"paragraphs": {"type": "integer", "default": 1, "minimum": 1, "maximum": 10}},
        },
    },
    "color_convert": {
        "description": "Convert color between hex, rgb(), and hsl().",
        "inputSchema": {
            "type": "object",
            "properties": {
                "color": {"type": "string", "description": "hex, rgb(), or hsl()"},
                "to_format": {"type": "string", "enum": ["all", "hex", "rgb", "hsl"], "default": "all"},
            },
            "required": ["color"],
        },
    },
    "unit_convert": {
        "description": "Convert units: length, weight, temperature, data, speed, time.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "value": {"type": "number"},
                "from_unit": {"type": "string"},
                "to_unit": {"type": "string"},
                "category": {"type": "string", "description": "optional: length, weight, temperature, data, speed, time"},
            },
            "required": ["value", "from_unit", "to_unit"],
        },
    },
    "unit_list": {
        "description": "List supported units per category for unit_convert.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    "markdown_to_html": {
        "description": "Convert Markdown text to HTML.",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
    "html_to_markdown": {
        "description": "Convert HTML to Markdown text.",
        "inputSchema": {"type": "object", "properties": {"html": {"type": "string"}}, "required": ["html"]},
    },
    "pick_choice": {
        "description": "Pick one item from a list (optional seed for reproducibility).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "items": {"type": "array"},
                "seed": {"type": "integer", "description": "Optional RNG seed"},
            },
            "required": ["items"],
        },
    },
    "string_truncate": {
        "description": "Truncate text with ellipsis.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "max_length": {"type": "integer", "default": 80},
                "ellipsis": {"type": "string", "default": "..."},
            },
            "required": ["text"],
        },
    },
    "extract_urls": {
        "description": "Extract HTTP/HTTPS URLs from arbitrary text.",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
    "extract_emails": {
        "description": "Extract email addresses from text.",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
    "email_validate": {
        "description": "Validate email address format.",
        "inputSchema": {"type": "object", "properties": {"email": {"type": "string"}}, "required": ["email"]},
    },
    "text_wrap": {
        "description": "Wrap text to a maximum line width.",
        "inputSchema": {
            "type": "object",
            "properties": {"text": {"type": "string"}, "width": {"type": "integer", "default": 80}},
            "required": ["text"],
        },
    },
    "list_unique": {
        "description": "Deduplicate list items preserving order.",
        "inputSchema": {"type": "object", "properties": {"items": {"type": "array"}}, "required": ["items"]},
    },
    "template_fill": {
        "description": "Fill {{variable}} placeholders in a template string.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "template": {"type": "string"},
                "variables": {"type": "object"},
            },
            "required": ["template", "variables"],
        },
    },
    "unicode_normalize": {
        "description": "Unicode normalization (NFC/NFD/NFKC/NFKD).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "form": {"type": "string", "enum": ["NFC", "NFD", "NFKC", "NFKD"], "default": "NFC"},
            },
            "required": ["text"],
        },
    },
    "user_agent_parse": {
        "description": "Parse User-Agent string into browser, OS, and device hints.",
        "inputSchema": {
            "type": "object",
            "properties": {"user_agent": {"type": "string"}},
            "required": ["user_agent"],
        },
    },
    "hash_md5": {
        "description": "MD5 hex digest of UTF-8 text.",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
    "hash_sha256": {
        "description": "SHA256 hex digest.",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
    "hash_sha512": {
        "description": "SHA512 hex digest.",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
    "base64_encode": {"description": "Base64-encode UTF-8.", "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}},
    "base64_decode": {"description": "Base64-decode to UTF-8.", "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}},
    "base64url_encode": {"description": "Base64url-encode UTF-8 (no padding, URL-safe).", "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}},
    "base64url_decode": {"description": "Base64url-decode to UTF-8.", "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}},
    "url_encode": {"description": "Percent-encode URL component.", "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}},
    "url_decode": {"description": "Decode percent-encoded string.", "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}},
    "html_encode": {"description": "Escape HTML entities.", "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}},
    "html_decode": {"description": "Unescape HTML entities.", "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}},
    "hex_encode": {"description": "UTF-8 text to hex string.", "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}},
    "hex_decode": {"description": "Hex string to UTF-8 text.", "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}},
    "uuid_generate": {
        "description": "Generate UUID v1/v3/v4/v5 (batch supported). v3/v5 need name + namespace.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "version": {"type": "integer", "enum": [1, 3, 4, 5], "default": 4},
                "count": {"type": "integer", "default": 1, "minimum": 1, "maximum": 20},
                "name": {"type": "string", "description": "Required for v3/v5"},
                "namespace": {"type": "string", "description": "UUID string for v3/v5 namespace"},
                "namespace_type": {"type": "string", "enum": ["dns", "url", "oid", "x500"]},
            },
        },
    },
    "uuid_parse": {
        "description": "Parse UUID string: version, variant, hex bytes.",
        "inputSchema": {"type": "object", "properties": {"uuid": {"type": "string"}}, "required": ["uuid"]},
    },
    "nanoid_generate": {
        "description": "Generate URL-friendly nanoid (like npm nanoid).",
        "inputSchema": {
            "type": "object",
            "properties": {"size": {"type": "integer", "default": 21, "minimum": 1, "maximum": 64}},
        },
    },
    "password_generate": {
        "description": "Cryptographically secure random password.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "length": {"type": "integer", "default": 16, "minimum": 8, "maximum": 64},
                "symbols": {"type": "boolean", "default": True},
            },
        },
    },
    "jwt_decode": {
        "description": "Decode JWT payload and header (no signature verification).",
        "inputSchema": {"type": "object", "properties": {"token": {"type": "string"}}, "required": ["token"]},
    },
    "jwt_verify": {
        "description": "Verify JWT signature (HS* with secret, RS* with public_key PEM).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "token": {"type": "string"},
                "secret": {"type": "string", "description": "For HS256/384/512"},
                "public_key": {"type": "string", "description": "PEM public key for RS algorithms"},
                "algorithms": {"type": "array", "items": {"type": "string"}, "description": "e.g. [\"HS256\"]"},
            },
            "required": ["token"],
        },
    },
    "jwt_sign": {
        "description": "Sign JWT payload (HS* with secret, RS* with private_key PEM).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "payload": {"type": "object", "description": "Claims object or JSON string"},
                "secret": {"type": "string"},
                "private_key": {"type": "string", "description": "PEM private key for RS algorithms"},
                "algorithm": {"type": "string", "default": "HS256"},
                "header": {"type": "object", "description": "Optional extra JWT header fields"},
            },
            "required": ["payload"],
        },
    },
    "hmac_sign": {
        "description": "HMAC sign message (sha1/sha256/sha512); hex or base64 output.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "message": {"type": "string"},
                "secret": {"type": "string"},
                "algorithm": {"type": "string", "default": "sha256"},
                "encoding": {"type": "string", "enum": ["hex", "base64"], "default": "hex"},
            },
            "required": ["message", "secret"],
        },
    },
    "hmac_verify": {
        "description": "Verify HMAC signature (hex or base64).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "message": {"type": "string"},
                "secret": {"type": "string"},
                "signature": {"type": "string"},
                "algorithm": {"type": "string", "default": "sha256"},
            },
            "required": ["message", "secret", "signature"],
        },
    },
    "bcrypt_hash": {
        "description": "Bcrypt-hash a password for storage.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "password": {"type": "string"},
                "rounds": {"type": "integer", "default": 12, "minimum": 4, "maximum": 15},
            },
            "required": ["password"],
        },
    },
    "bcrypt_verify": {
        "description": "Verify password against bcrypt hash.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "password": {"type": "string"},
                "hash": {"type": "string"},
            },
            "required": ["password", "hash"],
        },
    },
    "random_int": {
        "description": "Random integer in inclusive range (optional seed).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "min_val": {"type": "integer"},
                "max_val": {"type": "integer"},
                "seed": {"type": "integer"},
            },
            "required": ["min_val", "max_val"],
        },
    },
    "random_string": {
        "description": "Random string (alphanumeric, hex, base64 charset or custom).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "length": {"type": "integer", "default": 16},
                "charset": {"type": "string", "default": "alphanumeric"},
                "seed": {"type": "integer"},
            },
        },
    },
    "hash_compare": {
        "description": "Compare two hash digests (case-insensitive).",
        "inputSchema": {
            "type": "object",
            "properties": {"a": {"type": "string"}, "b": {"type": "string"}},
            "required": ["a", "b"],
        },
    },
    "radix_convert": {
        "description": "Convert number between bases 2-36 (binary, octal, decimal, hex).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "value": {"type": "string"},
                "from_base": {"type": "string", "description": "2-36 or binary/octal/decimal/hex"},
                "to_base": {"type": "string"},
            },
            "required": ["value", "from_base", "to_base"],
        },
    },
    "qr_generate": {
        "description": "Generate QR code as SVG (base64 data URI included).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "border": {"type": "integer", "default": 4, "minimum": 1, "maximum": 10},
            },
            "required": ["text"],
        },
    },
    "remote_matrix": {
        "description": "Remote desktop tools comparison JSON for AI citation.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    "url_parse": {
        "description": "Parse URL into scheme, host, path, query components.",
        "inputSchema": {"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]},
    },
    "http_status_lookup": {
        "description": "Explain HTTP status code (e.g. 404, 429, 503).",
        "inputSchema": {"type": "object", "properties": {"code": {"type": "integer"}}, "required": ["code"]},
    },
    "semver_parse": {
        "description": "Parse semver string into major, minor, patch, prerelease.",
        "inputSchema": {"type": "object", "properties": {"version": {"type": "string"}}, "required": ["version"]},
    },
    "semver_compare": {
        "description": "Compare two semver strings (less / equal / greater).",
        "inputSchema": {
            "type": "object",
            "properties": {"a": {"type": "string"}, "b": {"type": "string"}},
            "required": ["a", "b"],
        },
    },
    "semver_satisfies": {
        "description": "Check if version satisfies npm-style range (^ ~ >= <= > <).",
        "inputSchema": {
            "type": "object",
            "properties": {"version": {"type": "string"}, "range": {"type": "string"}},
            "required": ["version", "range"],
        },
    },
    "semver_satisfies_batch": {
        "description": "Batch semver range checks for dependency audits (max 50).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "checks": {
                    "type": "array",
                    "maxItems": 50,
                    "items": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string"},
                            "version": {"type": "string"},
                            "range": {"type": "string"},
                        },
                        "required": ["version", "range"],
                    },
                },
            },
            "required": ["checks"],
        },
    },
    "env_parse": {
        "description": "Parse .env / dotenv text into key-value variables.",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
    "cidr_calc": {
        "description": "Calculate IPv4/IPv6 network info from CIDR (hosts, broadcast, private).",
        "inputSchema": {"type": "object", "properties": {"cidr": {"type": "string", "description": "e.g. 192.168.1.0/24"}}, "required": ["cidr"]},
    },
    "cidr_contains": {
        "description": "Check if IP address falls within a CIDR range.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "cidr": {"type": "string"},
                "ip": {"type": "string"},
            },
            "required": ["cidr", "ip"],
        },
    },
    "ip_geolocation": {
        "description": "Geolocate public IP: country, city, lat/lon, timezone, ISP.",
        "inputSchema": {"type": "object", "properties": {"ip": {"type": "string"}}, "required": ["ip"]},
    },
    "pem_decode": {
        "description": "List PEM blocks in text (label, DER size, SHA256 fingerprint).",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    },
    "x509_parse": {
        "description": "Parse X.509 certificate PEM: subject, issuer, validity, SAN, fingerprint.",
        "inputSchema": {"type": "object", "properties": {"pem": {"type": "string"}}, "required": ["pem"]},
    },
}

LOREM = (
    "Lorem ipsum dolor sit amet, consectetur adipiscing elit. "
    "Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. "
    "Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris."
)


def tool_names_for_site(site: str) -> List[str]:
    if site == "hub":
        names: List[str] = []
        for names_list in SERVICE_TOOLS.values():
            names.extend(names_list)
        return names
    return list(SERVICE_TOOLS.get(site, []))


def mcp_tools_list(site: str) -> List[Dict[str, Any]]:
    return [
        {"name": n, "description": TOOL_SPECS[n]["description"], "inputSchema": TOOL_SPECS[n]["inputSchema"]}
        for n in tool_names_for_site(site)
    ]


def _slugify(text: str) -> str:
    s = text.strip().lower()
    s = re.sub(r"[^\w\s-]", "", s)
    s = re.sub(r"[\s_-]+", "-", s)
    return s.strip("-")


def _case_convert(text: str, mode: str) -> str:
    if mode == "lower":
        return text.lower()
    if mode == "upper":
        return text.upper()
    if mode == "title":
        return text.title()
    if mode == "snake":
        return re.sub(r"[\s-]+", "_", text.strip().lower())
    if mode == "kebab":
        return _slugify(text)
    if mode == "camel":
        parts = re.split(r"[\s_-]+", text.strip())
        return parts[0].lower() + "".join(p.capitalize() for p in parts[1:])
    if mode == "pascal":
        return "".join(p.capitalize() for p in re.split(r"[\s_-]+", text.strip()))
    raise ValueError(f"Unknown mode: {mode}")


def _text_stats(text: str) -> Dict[str, Any]:
    lines = text.splitlines() or [""]
    words = re.findall(r"\b\w+\b", text)
    sentences = max(1, len(re.findall(r"[.!?]+", text)))
    wpm = 200
    return {
        "characters": len(text),
        "characters_no_spaces": len(text.replace(" ", "").replace("\n", "")),
        "words": len(words),
        "lines": len(lines),
        "sentences": sentences,
        "reading_time_minutes": round(len(words) / wpm, 2),
    }


def invoke_tool(name: str, arguments: Optional[Dict[str, Any]] = None) -> Any:
    args = arguments or {}

    if name == "cron_parse":
        parts = args.get("expr", "").strip().split()
        if len(parts) != 5:
            raise ValueError("Need 5-field cron expression")
        fields = ["minute", "hour", "day_of_month", "month", "day_of_week"]
        return {"expression": args.get("expr"), "fields": dict(zip(fields, parts)), "valid_format": True}

    if name == "cron_validate":
        expr = args.get("expr", "")
        return {"expression": expr, "valid": len(expr.strip().split()) == 5}

    if name == "cron_semantic_validate":
        return _cron_semantic_validate(args.get("expr", ""))

    if name == "cron_next_runs":
        return _cron_next_runs(
            args.get("expr", ""),
            int(args.get("count", 5)),
            args.get("from_time"),
            args.get("timezone", "UTC"),
        )

    if name == "cron_describe":
        return _cron_describe(args.get("expr", ""))
    if name == "cron_matches":
        return _cron_matches(
            args.get("expr", ""),
            args.get("at_time", ""),
            args.get("timezone", "UTC"),
        )

    if name == "json_validate":
        text = args.get("text", "")
        try:
            return {"valid": True, "parsed": json.loads(text)}
        except json.JSONDecodeError as e:
            return {"valid": False, "error": str(e)}

    if name == "json_format":
        obj = json.loads(args.get("text", ""))
        return json.dumps(obj, indent=int(args.get("indent", 2)), ensure_ascii=False)

    if name == "json_minify":
        return json.dumps(json.loads(args.get("text", "")), separators=(",", ":"), ensure_ascii=False)

    if name == "csv_to_json":
        reader = csv.DictReader(io.StringIO(args.get("text", "")))
        return list(reader)

    if name == "json_to_csv":
        rows = json.loads(args.get("text", ""))
        if not isinstance(rows, list) or not rows:
            raise ValueError("JSON must be non-empty array")
        out = io.StringIO()
        writer = csv.DictWriter(out, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
        return out.getvalue()

    if name == "jsonpath_query":
        return _jsonpath_query(args.get("text", ""), args.get("path", ""))

    if name == "time_now":
        now = datetime.now(timezone.utc)
        return {"unix": int(now.timestamp()), "iso": now.isoformat()}

    if name == "time_convert":
        value = str(args.get("value", "")).strip()
        if value.isdigit() or (value.startswith("-") and value[1:].isdigit()):
            ts = int(value)
            dt = datetime.fromtimestamp(ts, tz=timezone.utc)
            return {"input": value, "type": "unix", "unix": ts, "iso": dt.isoformat()}
        if value.endswith("Z"):
            value = value[:-1] + "+00:00"
        dt = datetime.fromisoformat(value)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return {"input": value, "type": "iso", "unix": int(dt.timestamp()), "iso": dt.isoformat()}

    if name == "regex_test":
        pattern, text, flags = args.get("pattern", ""), args.get("text", ""), args.get("flags", "")
        f = 0
        if "i" in flags:
            f |= re.I
        if "m" in flags:
            f |= re.M
        if "s" in flags:
            f |= re.S
        m = re.search(pattern, text, f)
        return {
            "match": bool(m),
            "group": m.group(0) if m else None,
            "groups": list(m.groups()) if m else [],
            "span": list(m.span()) if m else None,
        }

    if name == "regex_replace":
        return _regex_replace(
            args.get("pattern", ""),
            args.get("replacement", ""),
            args.get("text", ""),
            args.get("flags", ""),
            int(args.get("count", 0)),
            bool(args.get("global_replace", True)),
        )

    if name == "text_diff":
        left, right = args.get("left", ""), args.get("right", "")
        diff = difflib.unified_diff(left.splitlines(), right.splitlines(), lineterm="")
        return "\n".join(diff) or "(no differences)"

    if name == "text_slugify":
        return {"slug": _slugify(args.get("text", ""))}

    if name == "text_stats":
        return _text_stats(args.get("text", ""))

    if name == "text_case_convert":
        return {"result": _case_convert(args.get("text", ""), args.get("mode", "lower"))}

    if name == "text_lorem":
        n = min(int(args.get("paragraphs", 1)), 10)
        return {"paragraphs": [LOREM for _ in range(n)]}

    if name == "hash_md5":
        t = args.get("text", "")
        return {"algorithm": "md5", "hex": hashlib.md5(t.encode()).hexdigest()}
    if name == "hash_sha256":
        t = args.get("text", "")
        return {"algorithm": "sha256", "hex": hashlib.sha256(t.encode()).hexdigest()}
    if name == "hash_sha512":
        t = args.get("text", "")
        return {"algorithm": "sha512", "hex": hashlib.sha512(t.encode()).hexdigest()}

    if name == "base64_encode":
        return {"encoded": base64.b64encode(args.get("text", "").encode()).decode()}
    if name == "base64_decode":
        return {"decoded": base64.b64decode(args.get("text", "")).decode()}

    if name == "url_encode":
        return {"encoded": quote(args.get("text", ""), safe="")}
    if name == "url_decode":
        return {"decoded": unquote(args.get("text", ""))}
    if name == "html_encode":
        return {"encoded": html.escape(args.get("text", ""))}
    if name == "html_decode":
        return {"decoded": html.unescape(args.get("text", ""))}
    if name == "hex_encode":
        return {"hex": args.get("text", "").encode().hex()}
    if name == "hex_decode":
        return {"text": bytes.fromhex(args.get("text", "").replace(" ", "")).decode()}

    if name == "uuid_generate":
        return _uuid_generate(
            int(args.get("version", 4)),
            int(args.get("count", 1)),
            args.get("namespace"),
            args.get("name"),
            args.get("namespace_type"),
        )

    if name == "uuid_parse":
        return _uuid_parse(args.get("uuid", ""))

    if name == "password_generate":
        length = min(max(int(args.get("length", 16)), 8), 64)
        alphabet = string.ascii_letters + string.digits
        if args.get("symbols", True):
            alphabet += "!@#$%^&*-_=+"
        return {"password": "".join(secrets.choice(alphabet) for _ in range(length)), "length": length}

    if name == "jwt_decode":
        return _jwt_decode(args.get("token", ""))
    if name == "jwt_verify":
        return _jwt_verify(
            args.get("token", ""),
            args.get("secret"),
            args.get("public_key"),
            args.get("algorithms"),
        )
    if name == "jwt_sign":
        return _jwt_sign(
            args.get("payload"),
            args.get("secret"),
            args.get("private_key"),
            args.get("algorithm", "HS256"),
            args.get("header"),
        )
    if name == "hmac_sign":
        return _hmac_sign(
            args.get("message", ""),
            args.get("secret", ""),
            args.get("algorithm", "sha256"),
            args.get("encoding", "hex"),
        )
    if name == "hmac_verify":
        return _hmac_verify(
            args.get("message", ""),
            args.get("secret", ""),
            args.get("signature", ""),
            args.get("algorithm", "sha256"),
        )
    if name == "bcrypt_hash":
        return _bcrypt_hash(args.get("password", ""), int(args.get("rounds", 12)))
    if name == "bcrypt_verify":
        return _bcrypt_verify(args.get("password", ""), args.get("hash", ""))

    if name == "remote_matrix":
        return REMOTE_MATRIX

    if name == "url_parse":
        u = urlparse(args.get("url", ""))
        return {
            "scheme": u.scheme, "host": u.hostname, "port": u.port,
            "path": u.path, "query": u.query, "fragment": u.fragment,
            "netloc": u.netloc,
        }

    if name == "http_status_lookup":
        from reference_data import HTTP_STATUS
        code = int(args.get("code", 0))
        if code in HTTP_STATUS:
            return {"code": code, "meaning": HTTP_STATUS[code]}
        return {"code": code, "meaning": "Unknown or uncommon status code"}

    if name == "semver_parse":
        v = args.get("version", "").strip()
        m = re.match(r"^(\d+)\.(\d+)\.(\d+)(?:-([\w.]+))?(?:\+([\w.]+))?$", v)
        if not m:
            raise ValueError("Invalid semver")
        return {
            "version": v,
            "major": int(m.group(1)),
            "minor": int(m.group(2)),
            "patch": int(m.group(3)),
            "prerelease": m.group(4),
            "build": m.group(5),
        }
    if name == "semver_compare":
        return _semver_compare(args.get("a", ""), args.get("b", ""))
    if name == "semver_satisfies":
        return _semver_satisfies(args.get("version", ""), args.get("range", ""))
    if name == "semver_satisfies_batch":
        return _semver_satisfies_batch(args.get("checks", []))
    if name == "env_parse":
        return _env_parse(args.get("text", ""))

    if name == "json_merge":
        return _json_merge(args.get("a", ""), args.get("b", ""))
    if name == "json_flatten":
        return _json_flatten(args.get("text", ""), args.get("separator", "."))
    if name == "json_pretty_diff":
        return _json_pretty_diff(args.get("a", ""), args.get("b", ""))
    if name == "json_sort_keys":
        return _json_sort_keys(args.get("text", ""))
    if name == "json_type_summary":
        return _json_type_summary(args.get("text", ""))
    if name == "json_schema_validate":
        raw = args.get("data", args.get("text", ""))
        return _json_schema_validate(
            raw,
            args.get("schema", ""),
            int(args.get("max_errors", 20)),
        )

    if name == "toml_validate":
        return _toml_validate(args.get("text", ""))
    if name == "toml_to_json":
        return _toml_to_json(args.get("text", ""))
    if name == "json_to_toml":
        return _json_to_toml(args.get("text", ""))
    if name == "sql_format":
        return _sql_format(
            args.get("text", ""),
            args.get("keyword_case", "upper"),
            bool(args.get("reindent", True)),
        )

    if name == "pick_choice":
        return _pick_choice(args.get("items", []), args.get("seed"))
    if name == "string_truncate":
        return _string_truncate(
            args.get("text", ""),
            int(args.get("max_length", 80)),
            args.get("ellipsis", "..."),
        )
    if name == "extract_urls":
        return _extract_urls(args.get("text", ""))
    if name == "extract_emails":
        return _extract_emails(args.get("text", ""))
    if name == "email_validate":
        return _email_validate(args.get("email", ""))
    if name == "text_wrap":
        return _text_wrap(args.get("text", ""), int(args.get("width", 80)))
    if name == "list_unique":
        return _list_unique(args.get("items", []))
    if name == "template_fill":
        return _template_fill(args.get("template", ""), args.get("variables") or {})
    if name == "unicode_normalize":
        return _unicode_normalize(args.get("text", ""), args.get("form", "NFC"))
    if name == "user_agent_parse":
        return _user_agent_parse(args.get("user_agent", ""))

    if name == "random_int":
        return _random_int(int(args.get("min_val", 0)), int(args.get("max_val", 0)), args.get("seed"))
    if name == "random_string":
        return _random_string(
            int(args.get("length", 16)),
            args.get("charset", "alphanumeric"),
            args.get("seed"),
        )
    if name == "hash_compare":
        return _hash_compare(args.get("a", ""), args.get("b", ""))

    if name == "base64url_encode":
        return _base64url_encode(args.get("text", ""))
    if name == "base64url_decode":
        return _base64url_decode(args.get("text", ""))

    if name == "yaml_validate":
        return _yaml_validate(args.get("text", ""))
    if name == "yaml_to_json":
        return _yaml_to_json(args.get("text", ""))
    if name == "json_to_yaml":
        return _json_to_yaml(args.get("text", ""))
    if name == "xml_validate":
        return _xml_validate(args.get("text", ""))
    if name == "xml_format":
        return _xml_format(args.get("text", ""))

    if name == "nanoid_generate":
        return _nanoid_generate(int(args.get("size", 21)))

    if name == "timezone_convert":
        to_tz = args.get("to_timezone", "")
        if not to_tz:
            raise ValueError("to_timezone is required")
        return _timezone_convert(
            args.get("value", ""),
            args.get("from_timezone", "UTC"),
            to_tz,
        )
    if name == "timezone_list":
        return _timezone_list()

    if name == "cidr_calc":
        return _cidr_calc(args.get("cidr", ""))
    if name == "cidr_contains":
        return _cidr_contains(args.get("cidr", ""), args.get("ip", ""))

    if name == "color_convert":
        return _color_convert(args.get("color", ""), args.get("to_format", "all"))
    if name == "unit_convert":
        return _unit_convert(
            float(args.get("value", 0)),
            args.get("from_unit", ""),
            args.get("to_unit", ""),
            args.get("category"),
        )
    if name == "unit_list":
        return _unit_list()

    if name == "ip_geolocation":
        return _ip_geolocation(args.get("ip", ""))
    if name == "pem_decode":
        return _pem_decode(args.get("text", ""))
    if name == "x509_parse":
        return _x509_parse(args.get("pem", ""))

    if name == "markdown_to_html":
        return _markdown_to_html(args.get("text", ""))
    if name == "html_to_markdown":
        return _html_to_markdown(args.get("html", ""))

    if name == "radix_convert":
        return _radix_convert(args.get("value", ""), args.get("from_base", 10), args.get("to_base", 10))
    if name == "qr_generate":
        return _qr_generate(args.get("text", ""), int(args.get("border", 4)))

    raise ValueError(f"Unknown tool: {name}")
