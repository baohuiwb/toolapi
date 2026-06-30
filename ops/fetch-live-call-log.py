#!/usr/bin/env python3
"""Read vps-live.json clusterCallLog from 189."""
import json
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
    c.connect(host, username=user, password=env["JUMP_PASS"], timeout=30)
    sftp = c.open_sftp()
    with sftp.open("/home/wzm/vps-manager/www/services/vps-live.json", "r") as f:
        d = json.load(f)
    sftp.close()
    c.close()
    log = d.get("clusterCallLog") or []
    stats = d.get("clusterStats") or {}
    print("clusterStats:", json.dumps(stats, ensure_ascii=False))
    print("clusterCallLog count:", len(log))
    if log:
        print("latest:", json.dumps(log[0], ensure_ascii=False))
    return 0 if log else 1


if __name__ == "__main__":
    sys.exit(main())
