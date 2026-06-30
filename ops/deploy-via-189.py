#!/usr/bin/env python3
"""Windows-friendly deploy-via-189 (mirrors deploy-via-189.sh)."""
from __future__ import annotations

import sys
from pathlib import Path

import paramiko

TAPI = Path(__file__).resolve().parents[1]
ENV = TAPI / "deploy.local.env"

APP_FILES = [
    "main.py", "mcp_discovery.py", "gateway.py", "hub_pages.py", "sponsors_catalog.py",
    "agent_catalog.py", "agent_catalog_data.py", "manifest_cache.py", "dev_tools_extra.py",
    "ai_agent_extra.py", "json_schema_extra.py", "tool_registry.py", "mcp_transport.py",
    "llms_full.py", "reference_data.py", "ai_catalog.py", "devutils_extra.py",
    "convert_extra.py", "cron_extra.py", "ip_geo.py", "format_extra.py", "uuid_extra.py",
    "json_extra.py", "regex_extra.py", "toml_extra.py", "crypto_extra.py", "text_parse_extra.py",
    "cert_extra.py", "sql_extra.py", "requirements.txt", "MCP-REGISTRY.md",
]


def load_env() -> dict[str, str]:
    env: dict[str, str] = {}
    for line in ENV.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    return env


def main() -> int:
    env = load_env()
    user, host = env["JUMP"].split("@", 1)
    pw = env["JUMP_PASS"]
    remote_base = f"/home/{user}/toolapi"

    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    print(f"Connecting {env['JUMP']} ...")
    c.connect(host, username=user, password=pw, timeout=30)
    sftp = c.open_sftp()

    def ssh(cmd: str, timeout: int = 300) -> int:
        _, stdout, stderr = c.exec_command(cmd, timeout=timeout, get_pty=True)
        out = stdout.read().decode("utf-8", errors="replace")
        err = stderr.read().decode("utf-8", errors="replace")
        code = stdout.channel.recv_exit_status()
        if out:
            print(out.rstrip())
        if err and code != 0:
            print(err, file=sys.stderr)
        return code

    ssh(f"mkdir -p {remote_base}/app {remote_base}/promote {remote_base}/ops")

    for f in APP_FILES:
        local = TAPI / "app" / f
        if local.is_file():
            sftp.put(str(local), f"{remote_base}/app/{f}")
            print(f"  app/{f}")

    for extra in ["cloudflare_ai_rules.py", "remote-deploy-hub.sh", "remote-deploy-all.sh", "verify-all.sh"]:
        local = TAPI / extra
        if local.is_file():
            sftp.put(str(local), f"{remote_base}/{extra}")

    def sftp_mkdirs(sftp: paramiko.SFTPClient, remote_path: str) -> None:
        parts = remote_path.replace("\\", "/").split("/")
        cur = ""
        for part in parts[:-1]:
            if not part:
                continue
            cur = f"{cur}/{part}" if cur else part
            try:
                sftp.stat(cur)
            except FileNotFoundError:
                sftp.mkdir(cur)

    for sub in ["schemas", "static"]:
        local_dir = TAPI / "app" / sub
        if local_dir.is_dir():
            for p in local_dir.rglob("*"):
                if p.is_file():
                    rel = p.relative_to(local_dir).as_posix()
                    remote = f"{remote_base}/app/{sub}/{rel}"
                    sftp_mkdirs(sftp, remote)
                    sftp.put(str(p), remote)

    promote = TAPI / "promote"
    if promote.is_dir():
        for p in promote.iterdir():
            if p.is_file():
                sftp.put(str(p), f"{remote_base}/promote/{p.name}")

    ops = TAPI / "ops"
    if ops.is_dir():
        for p in ops.iterdir():
            if p.is_file() and not p.name.startswith("_"):
                sftp.put(str(p), f"{remote_base}/ops/{p.name}")

    sftp.close()
    print("=== remote-deploy-hub ===")
    if ssh("bash ~/toolapi/remote-deploy-hub.sh") != 0:
        c.close()
        return 1
    print("=== CF rules + purge ===")
    ssh("bash -lc 'source ~/.cloudflare.env && python3 ~/toolapi/cloudflare_ai_rules.py'" ) 
    ssh("bash -lc 'source ~/.cloudflare.env && python3 ~/toolapi/ops/cf-purge-discovery.py && python3 ~/toolapi/ops/ping-indexnow.py'")
    c.close()
    print("Deploy sync complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
