#!/usr/bin/env python3
"""Smoke test v2.0 tools locally."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from crypto_extra import bcrypt_hash, bcrypt_verify, hmac_sign, hmac_verify, jwt_sign, jwt_verify
from tool_registry import invoke_tool, tool_names_for_site


def hub_tool_count() -> int:
    return len(tool_names_for_site("hub"))

SAMPLE_CERT = """-----BEGIN CERTIFICATE-----
MIIDazCCAlOgAwIBAgIUXexample0000000000000000000000000000000000
-----END CERTIFICATE-----"""


def ok(name: str, result) -> None:
    print(f"OK {name}: {json.dumps(result, ensure_ascii=False)[:120]}")


def main() -> int:
    print("hub tools", hub_tool_count())
    assert hub_tool_count() == 95, hub_tool_count()

    toml = 'title = "ToolAPI"\nversion = "2.0.0"\n'
    ok("toml_validate", invoke_tool("toml_validate", {"text": toml}))
    ok("toml_to_json", invoke_tool("toml_to_json", {"text": toml}))
    ok("json_to_toml", invoke_tool("json_to_toml", {"text": '{"a":1}'}))

    sig = hmac_sign("hello", "secret", "sha256")
    ok("hmac_verify", hmac_verify("hello", "secret", sig["signature"]))

    signed = jwt_sign({"sub": "test"}, secret="s3cret", algorithm="HS256")
    ok("jwt_verify", jwt_verify(signed["token"], secret="s3cret", algorithms=["HS256"]))

    hashed = bcrypt_hash("pass123", rounds=4)
    ok("bcrypt_verify", bcrypt_verify("pass123", hashed["hash"]))

    ok("unicode_normalize", invoke_tool("unicode_normalize", {"text": "café", "form": "NFC"}))
    ok("user_agent_parse", invoke_tool("user_agent_parse", {
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0 Safari/537.36"
    }))
    ok("sql_format", invoke_tool("sql_format", {"text": "select a,b from t where id=1"}))

    for site in ("json", "hash", "regex", "remote"):
        names = tool_names_for_site(site)
        print(f"{site} tools: {len(names)}")

    print("ALL SMOKE PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
