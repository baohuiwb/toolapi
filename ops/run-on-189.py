#!/usr/bin/env python3
"""Upload and run a bash script on 189 jump host."""
import sys
from pathlib import Path

import paramiko

ROOT = Path(__file__).resolve().parents[2]
ENV = ROOT / "toolapi" / "deploy.local.env"


def load_env() -> dict[str, str]:
    env: dict[str, str] = {}
    for line in ENV.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    return env


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: run-on-189.py <local-script.sh> [args...]")
        return 1
    script = Path(sys.argv[1]).resolve()
    extra = " ".join(sys.argv[2:])
    env = load_env()
    user, host = env["JUMP"].split("@", 1)
    remote = f"/tmp/{script.name}"

    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(host, username=user, password=env["JUMP_PASS"], timeout=30)
    sftp = c.open_sftp()
    sftp.put(str(script), remote)
    if ENV.is_file():
        sftp.put(str(ENV), "/tmp/deploy.local.env")
    sftp.close()
    cmd = f"chmod +x {remote} && ENV_FILE=/tmp/deploy.local.env bash {remote} {extra}"
    _, stdout, stderr = c.exec_command(cmd, get_pty=True, timeout=600)
    out = stdout.read().decode("utf-8", errors="replace")
    err = stderr.read().decode("utf-8", errors="replace")
    code = stdout.channel.recv_exit_status()
    print(out)
    if err:
        print(err, file=sys.stderr)
    c.close()
    return code


if __name__ == "__main__":
    sys.exit(main())
