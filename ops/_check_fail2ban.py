#!/usr/bin/env python3
"""Quick fail2ban + SSH exposure check across ToolAPI cluster."""
import re
import sys
from pathlib import Path

import paramiko

ROOT = Path(__file__).resolve().parents[1]
ENV = ROOT / "deploy.local.env"

VPS = [
    ("hub", "140.246.38.7"),
    ("cron", "101.91.166.23"),
    ("json", "101.91.211.160"),
    ("remote", "203.33.214.114"),
    ("time", "140.246.12.16"),
    ("hash", "140.246.61.219"),
    ("regex", "101.91.161.1"),
]


def load_env(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v.strip()
    return out


def run(client: paramiko.SSHClient, cmd: str, timeout: int = 25) -> tuple[int, str]:
    _, stdout, stderr = client.exec_command(cmd, timeout=timeout)
    out = stdout.read().decode("utf-8", errors="replace")
    err = stderr.read().decode("utf-8", errors="replace")
    code = stdout.channel.recv_exit_status()
    return code, (out + err).strip()


def check_node(ip: str, password: str) -> dict:
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(ip, username="root", password=password, timeout=20)
    code, f2b = run(
        c,
        "systemctl is-active fail2ban 2>/dev/null; "
        "fail2ban-client status sshd 2>/dev/null | head -5; "
        "grep -E '^PasswordAuthentication|^PermitRootLogin' /etc/ssh/sshd_config 2>/dev/null | grep -v '#'",
    )
    banned = 0
    m = re.search(r"Currently banned:\s*(\d+)", f2b)
    if m:
        banned = int(m.group(1))
    failed = 0
    m = re.search(r"Total failed:\s*(\d+)", f2b)
    if m:
        failed = int(m.group(1))
    _, recent = run(
        c,
        "grep 'Failed password' /var/log/auth.log 2>/dev/null | tail -3 || "
        "grep 'Failed password' /var/log/secure 2>/dev/null | tail -3",
    )
    c.close()
    active = "active" in f2b.splitlines()[0] if f2b else False
    return {
        "fail2ban_active": active,
        "banned": banned,
        "total_failed": failed,
        "sshd_config": f2b,
        "recent_fails": recent,
        "err": None if code == 0 else f2b,
    }


def main() -> int:
    env = load_env(ENV)
    jump = env.get("JUMP", "wzm@192.168.199.189")
    jump_pass = env.get("JUMP_PASS", "")
    vps_pass = env.get("VPS_PASS", "")
    user, host = jump.split("@", 1)

    print("=== 189 jump ===")
    jc = paramiko.SSHClient()
    jc.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    jc.connect(host, username=user, password=jump_pass, timeout=20)
    _, out = run(jc, "systemctl is-active fail2ban 2>/dev/null || echo no-fail2ban")
    print(f"fail2ban: {out.splitlines()[0] if out else 'unknown'}")
    jc.close()

    print("\n=== 7 VPS (root SSH) ===")
    for name, ip in VPS:
        try:
            r = check_node(ip, vps_pass)
            status = "OK" if r["fail2ban_active"] else "WARN"
            print(
                f"{status} {name:6} {ip}  fail2ban={'active' if r['fail2ban_active'] else 'DOWN'}  "
                f"banned={r['banned']}  total_failed={r['total_failed']}"
            )
            if r["recent_fails"]:
                print(f"       recent: {r['recent_fails'].splitlines()[-1][:100]}")
        except Exception as e:
            print(f"FAIL {name:6} {ip}  {e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
