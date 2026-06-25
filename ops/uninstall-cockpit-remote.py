#!/usr/bin/env python3
"""Upload and run uninstall-cockpit.sh on 189."""
import sys
from pathlib import Path

import paramiko

ROOT = Path(__file__).resolve().parents[2]
ENV = ROOT / "toolapi" / "deploy.local.env"
SCRIPT = ROOT / "vps-manager" / "uninstall-cockpit.sh"


def main() -> int:
    env: dict[str, str] = {}
    for line in ENV.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    jump = env["JUMP"]
    user, host = jump.split("@", 1)
    pw = env["JUMP_PASS"]

    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(host, username=user, password=pw, timeout=30)
    sftp = c.open_sftp()
    sftp.put(str(SCRIPT), "/tmp/uninstall-cockpit.sh")
    sftp.close()
    _, stdout, stderr = c.exec_command(
        f"chmod +x /tmp/uninstall-cockpit.sh && bash /tmp/uninstall-cockpit.sh {pw!r}",
        get_pty=True,
        timeout=600,
    )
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
