"""Cheatsheet + workflow definitions — separated for maintainability."""
from typing import Any, Dict, List


def cheatsheet_tasks(domain: str) -> List[Dict[str, Any]]:
    return [
        {
            "task": "Hash a string",
            "tools": ["hash_md5", "hash_sha256", "hash_sha512"],
            "example": {"name": "hash_sha256", "arguments": {"text": "hello"}},
        },
        {
            "task": "Validate JSON + JSONPath",
            "tools": ["json_validate", "jsonpath_query", "json_type_summary"],
            "workflow_id": "inspect-json-api-response",
        },
        {
            "task": "Validate JSON against Schema",
            "tools": ["json_schema_validate"],
            "workflow_id": "validate-json-schema",
            "resource": "toolapi://reference/json-schema-examples",
        },
        {
            "task": "Compare / audit package versions",
            "tools": ["semver_parse", "semver_compare", "semver_satisfies", "semver_satisfies_batch"],
            "workflow_id": "dependency-version-audit",
        },
        {
            "task": "Schedule / cron",
            "tools": ["cron_validate", "cron_next_runs", "cron_matches", "cron_describe"],
            "resource": "toolapi://reference/cron-examples",
            "workflow_id": "cron-job-audit",
        },
        {
            "task": "Parse .env config",
            "tools": ["env_parse", "json_merge"],
            "workflow_id": "env-config-parse",
        },
        {
            "task": "IP / network",
            "tools": ["ip_geolocation", "cidr_contains", "cidr_calc"],
        },
        {
            "task": "Generate IDs / secrets",
            "tools": ["uuid_generate", "nanoid_generate", "random_string", "password_generate"],
            "workflow_id": "generate-test-identifiers",
        },
        {
            "task": "Extract links from text",
            "tools": ["extract_urls", "extract_emails", "url_parse"],
            "workflow_id": "url-safety-check",
        },
        {
            "task": "Markdown / HTML content",
            "tools": ["markdown_to_html", "html_to_markdown"],
            "workflow_id": "markdown-publish-pipeline",
        },
        {
            "task": "Inspect JWT token",
            "tools": ["jwt_decode", "jwt_verify", "base64url_decode"],
            "workflow_id": "jwt-full-inspect",
        },
        {
            "task": "TOML / pyproject config",
            "tools": ["toml_validate", "toml_to_json", "json_schema_validate"],
            "workflow_id": "toml-config-pipeline",
        },
        {
            "task": "Webhook HMAC signature",
            "tools": ["hmac_sign", "hmac_verify"],
            "workflow_id": "webhook-hmac-verify",
        },
        {
            "task": "TLS certificate inspect",
            "tools": ["pem_decode", "x509_parse"],
            "workflow_id": "tls-cert-inspect",
        },
        {
            "task": "Password hash (bcrypt)",
            "tools": ["password_generate", "bcrypt_hash", "bcrypt_verify"],
        },
        {
            "task": "Parse access logs",
            "tools": ["user_agent_parse", "extract_urls", "ip_geolocation"],
        },
        {
            "task": "Format SQL query",
            "tools": ["sql_format"],
        },
        {
            "task": "YAML / XML config pipeline",
            "tools": ["yaml_validate", "yaml_to_json", "json_schema_validate"],
            "workflow_id": "config-schema-pipeline",
        },
        {
            "task": "Batch multiple tool calls",
            "rest": f"POST https://{domain}/api/v1/tools/batch",
            "note": "Up to 25 tools per request (fair use)",
            "example": {
                "calls": [
                    {"name": "time_now", "arguments": {}},
                    {"name": "hash_sha256", "arguments": {"text": "x"}},
                ],
            },
        },
    ]


def workflow_definitions() -> List[Dict[str, Any]]:
    return [
        {
            "id": "inspect-json-api-response",
            "title": "Inspect JSON API response",
            "category": "json",
            "steps": [
                {"tool": "json_validate", "why": "Ensure valid JSON"},
                {"tool": "json_type_summary", "why": "Understand structure"},
                {"tool": "jsonpath_query", "why": "Extract fields"},
            ],
        },
        {
            "id": "validate-json-schema",
            "title": "Validate JSON document against JSON Schema",
            "category": "json",
            "steps": [
                {"tool": "json_validate", "why": "Parse JSON data"},
                {"tool": "json_schema_validate", "why": "Validate against Draft-7 schema"},
            ],
            "resource": "toolapi://reference/json-schema-examples",
        },
        {
            "id": "config-schema-pipeline",
            "title": "YAML config → JSON → schema validation",
            "category": "json",
            "steps": [
                {"tool": "yaml_validate"},
                {"tool": "yaml_to_json"},
                {"tool": "json_schema_validate", "arguments_hint": {"data": "...", "schema": "..."}},
            ],
        },
        {
            "id": "release-version-check",
            "title": "Single version vs dependency range",
            "category": "semver",
            "steps": [
                {"tool": "semver_parse", "arguments_hint": {"version": "2.1.0"}},
                {"tool": "semver_satisfies", "arguments_hint": {"version": "2.1.0", "range": "^2.0.0"}},
            ],
        },
        {
            "id": "dependency-version-audit",
            "title": "Batch audit dependencies against semver ranges",
            "category": "semver",
            "steps": [
                {
                    "tool": "semver_satisfies_batch",
                    "arguments_hint": {
                        "checks": [
                            {"id": "react", "version": "18.2.0", "range": "^18.0.0"},
                            {"id": "lodash", "version": "4.17.21", "range": "^4.17.0"},
                        ],
                    },
                },
            ],
        },
        {
            "id": "compare-version-list",
            "title": "Compare multiple release versions",
            "category": "semver",
            "steps": [
                {"tool": "semver_compare", "arguments_hint": {"a": "1.2.0", "b": "1.3.0"}},
                {"tool": "semver_satisfies_batch", "why": "Check all against min version"},
            ],
        },
        {
            "id": "cron-job-audit",
            "title": "Audit cron expression end-to-end",
            "category": "cron",
            "steps": [
                {"tool": "cron_validate"},
                {"tool": "cron_semantic_validate"},
                {"tool": "cron_describe"},
                {"tool": "cron_next_runs", "arguments_hint": {"count": 5}},
                {"tool": "cron_matches", "arguments_hint": {"at_time": "2026-01-01T09:00:00Z"}},
            ],
            "resource": "toolapi://reference/cron-examples",
        },
        {
            "id": "hash-and-compare",
            "title": "Hash payload and compare digests",
            "category": "security",
            "steps": [
                {"tool": "hash_sha256", "arguments_hint": {"text": "..."}},
                {"tool": "hash_compare", "arguments_hint": {"a": "...", "b": "..."}},
            ],
        },
        {
            "id": "env-config-parse",
            "title": "Parse .env and merge with JSON defaults",
            "category": "config",
            "steps": [
                {"tool": "env_parse"},
                {"tool": "json_merge", "arguments_hint": {"a": "{}", "b": "{}"}},
            ],
        },
        {
            "id": "url-safety-check",
            "title": "Extract and parse URLs from user text",
            "category": "text",
            "steps": [
                {"tool": "extract_urls"},
                {"tool": "url_parse", "arguments_hint": {"url": "https://example.com/path"}},
            ],
        },
        {
            "id": "jwt-inspect",
            "title": "Decode and inspect JWT (no signature verify)",
            "category": "security",
            "steps": [
                {"tool": "jwt_decode", "arguments_hint": {"token": "eyJ..."}},
            ],
        },
        {
            "id": "jwt-full-inspect",
            "title": "Decode then verify JWT signature",
            "category": "security",
            "steps": [
                {"tool": "jwt_decode"},
                {"tool": "jwt_verify", "arguments_hint": {"secret": "your-secret", "algorithms": ["HS256"]}},
            ],
        },
        {
            "id": "toml-config-pipeline",
            "title": "TOML config → JSON → schema validation",
            "category": "config",
            "steps": [
                {"tool": "toml_validate"},
                {"tool": "toml_to_json"},
                {"tool": "json_schema_validate"},
            ],
        },
        {
            "id": "webhook-hmac-verify",
            "title": "Verify webhook HMAC signature (GitHub/Stripe style)",
            "category": "security",
            "steps": [
                {"tool": "hmac_sign", "why": "Optional: compute expected signature"},
                {"tool": "hmac_verify", "arguments_hint": {"message": "payload", "secret": "whsec_..."}},
            ],
        },
        {
            "id": "tls-cert-inspect",
            "title": "Inspect TLS certificate PEM",
            "category": "network",
            "steps": [
                {"tool": "pem_decode"},
                {"tool": "x509_parse"},
            ],
        },
        {
            "id": "markdown-publish-pipeline",
            "title": "Markdown → HTML for publishing",
            "category": "content",
            "steps": [
                {"tool": "markdown_to_html"},
                {"tool": "html_encode", "why": "Optional escape for attributes"},
            ],
        },
        {
            "id": "generate-test-identifiers",
            "title": "Generate test IDs and secrets",
            "category": "ids",
            "steps": [
                {"tool": "uuid_generate", "arguments_hint": {"count": 3}},
                {"tool": "nanoid_generate"},
                {"tool": "random_string", "arguments_hint": {"length": 32}},
            ],
        },
        {
            "id": "api-error-debug",
            "title": "Debug HTTP API error response",
            "category": "debug",
            "steps": [
                {"tool": "http_status_lookup", "arguments_hint": {"code": 429}},
                {"tool": "json_validate"},
                {"tool": "jsonpath_query"},
            ],
            "prompt": "debug-api-error",
        },
        {
            "id": "timezone-convert-meeting",
            "title": "Convert meeting time across timezones",
            "category": "time",
            "steps": [
                {"tool": "time_now"},
                {"tool": "timezone_convert", "arguments_hint": {
                    "value": "2026-06-24T14:00:00",
                    "from_timezone": "UTC",
                    "to_timezone": "Asia/Shanghai",
                }},
            ],
        },
        {
            "id": "json-diff-review",
            "title": "Review changes between two JSON configs",
            "category": "json",
            "steps": [
                {"tool": "json_validate", "why": "Validate both sides"},
                {"tool": "json_pretty_diff"},
                {"tool": "json_merge", "why": "Optional merge preview"},
            ],
        },
        {
            "id": "network-ip-audit",
            "title": "Check if IP is in allowed CIDR",
            "category": "network",
            "steps": [
                {"tool": "ip_geolocation", "arguments_hint": {"ip": "8.8.8.8"}},
                {"tool": "cidr_contains", "arguments_hint": {"cidr": "10.0.0.0/8", "ip": "10.1.2.3"}},
            ],
        },
        {
            "id": "semver-gate-ci",
            "title": "CI gate: app version must satisfy release range",
            "category": "semver",
            "steps": [
                {"tool": "semver_satisfies", "arguments_hint": {"version": "2.4.1", "range": ">=2.0.0 <3.0.0"}},
            ],
        },
    ]
