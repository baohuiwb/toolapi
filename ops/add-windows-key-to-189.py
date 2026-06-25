#!/usr/bin/env python3
"""Append a public key to wzm@189 authorized_keys if not present."""
import sys
from pathlib import Path

import paramiko

ROOT = Path(__file__).resolve().parents[2]
ENV = ROOT / "toolapi" / "deploy.local.env"
PUB = Path.home() / ".ssh" / "id_ed25519.pub"

WIN_PUB = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIFSOGgA7mDcX5PzU6MTYxzwIupW49u6f4kr+PbI+GQ+g devapp-windows-admin"


def load_env() -> dict[str, str]:
    env: dict[str, str] = {}
    for line in ENV.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    return env


def main() -> int:
    pub = PUB.read_text(encoding="utf-8").strip() if PUB.is_file() else WIN_PUB.strip()
    env = load_env()
    user, host = env["JUMP"].split("@", 1)
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(host, username=user, password=env["JUMP_PASS"], timeout=30)
    cmd = (
        "mkdir -p ~/.ssh && chmod 700 ~/.ssh && "
        f"grep -qF '{pub}' ~/.ssh/authorized_keys 2>/dev/null || "
        f"echo '{pub}' >> ~/.ssh/authorized_keys && "
        "chmod 600 ~/.ssh/authorized_keys && echo OK"
    )
    _, stdout, stderr = c.exec_command(cmd)
    out = stdout.read().decode()
    err = stderr.read().decode()
    code = stdout.channel.recv_exit_status()
    print(out or err)
    c.close()
    return code


if __name__ == "__main__":
    sys.exit(main())
