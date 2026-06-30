#!/usr/bin/env python3
"""Run remote-deploy-all.sh on 189 with long timeout and streamed output."""
import sys
from pathlib import Path

import paramiko

ENV = Path(__file__).resolve().parents[1] / "deploy.local.env"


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
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    print(f"Connecting {env['JUMP']} ...", flush=True)
    c.connect(host, username=user, password=env["JUMP_PASS"], timeout=30)
    cmd = "bash ~/toolapi/remote-deploy-all.sh"
    print(f"=== {cmd} ===", flush=True)
    _, stdout, stderr = c.exec_command(cmd, timeout=2400, get_pty=True)
    for line in iter(stdout.readline, ""):
        print(line, end="")
    code = stdout.channel.recv_exit_status()
    err = stderr.read().decode("utf-8", errors="replace")
    if err:
        print(err, file=sys.stderr)
    c.close()
    print(f"exit {code}")
    return code


if __name__ == "__main__":
    sys.exit(main())
