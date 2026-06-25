#!/usr/bin/env python3
"""One-shot: upload server.json and run MCP Registry publish on jump host."""
import os
import sys
from pathlib import Path

import paramiko

ROOT = Path(__file__).resolve().parents[1]
ENV = ROOT / "deploy.local.env"


def load_env(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if not path.is_file():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v.strip()
    return out


def main() -> int:
    env = load_env(ENV)
    jump = env.get("JUMP", "wzm@192.168.199.189")
    password = env.get("JUMP_PASS", "")
    if "@" not in jump:
        print("JUMP must be user@host")
        return 1
    user, host = jump.split("@", 1)

    server_json = ROOT / "promote" / "server.json"
    publish_sh = ROOT / "ops" / "mcp-registry-publish.sh"
    if not server_json.is_file():
        print(f"Missing {server_json}")
        return 1

    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    print(f"Connecting {jump} ...")
    client.connect(host, username=user, password=password, timeout=30)

    cmds = [
        "mkdir -p ~/toolapi/promote ~/toolapi/ops",
    ]
    for c in cmds:
        client.exec_command(c)

    sftp = client.open_sftp()
    sftp.put(str(server_json), "/home/wzm/toolapi/promote/server.json")
    if publish_sh.is_file():
        sftp.put(str(publish_sh), "/home/wzm/toolapi/ops/mcp-registry-publish.sh")
    dns_sh = ROOT / "ops" / "mcp-registry-dns-setup.sh"
    if dns_sh.is_file():
        sftp.put(str(dns_sh), "/home/wzm/toolapi/ops/mcp-registry-dns-setup.sh")
    sftp.close()

    print("Running mcp-registry-publish.sh ...")
    stdin, stdout, stderr = client.exec_command(
        "bash ~/toolapi/ops/mcp-registry-publish.sh",
        get_pty=True,
        timeout=300,
    )
    out = stdout.read().decode("utf-8", errors="replace")
    err = stderr.read().decode("utf-8", errors="replace")
    code = stdout.channel.recv_exit_status()
    print(out)
    if err:
        print(err, file=sys.stderr)
    client.close()
    return code


if __name__ == "__main__":
    sys.exit(main())
