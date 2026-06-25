#!/usr/bin/env python3
"""Upload ~/.cloudflare.env to 189 from local cloudflare.local.env (gitignored)."""
import sys
from pathlib import Path

import paramiko

ROOT = Path(__file__).resolve().parents[2]
ENV = ROOT / "toolapi" / "deploy.local.env"
CF_LOCAL = ROOT / "toolapi" / "cloudflare.local.env"


def load_env(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if not path.is_file():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def main() -> int:
    example = ROOT / "toolapi" / "cloudflare.local.env.example"
    if not CF_LOCAL.is_file():
        if example.is_file():
            CF_LOCAL.write_text(example.read_text(encoding="utf-8"), encoding="utf-8")
            print(f"Created {CF_LOCAL} from example — edit CLOUDFLARE_API_TOKEN, then re-run.")
        else:
            print(f"Missing {CF_LOCAL} — copy cloudflare.local.env.example and fill CLOUDFLARE_API_TOKEN")
        return 1
    cf = load_env(CF_LOCAL)
    token = cf.get("CLOUDFLARE_API_TOKEN", "")
    if not token or "在此填入" in token or token.startswith("your_"):
        print("Set a real CLOUDFLARE_API_TOKEN in cloudflare.local.env")
        return 1
    deploy = load_env(ENV)
    user, host = deploy["JUMP"].split("@", 1)
    body = "\n".join(
        f"{k}={cf[k]}"
        for k in (
            "CLOUDFLARE_API_TOKEN",
            "CLOUDFLARE_ACCOUNT_ID",
            "CLOUDFLARE_ZONE_ID",
            "DOMAIN",
            "VPS_PASS",
        )
        if cf.get(k)
    ) + "\n"
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(host, username=user, password=deploy["JUMP_PASS"], timeout=30)
    sftp = c.open_sftp()
    with sftp.file("/home/wzm/.cloudflare.env", "w") as f:
        f.write(body)
    sftp.close()
    c.exec_command("chmod 600 ~/.cloudflare.env")
    _, stdout, _ = c.exec_command(
        "bash -lc 'set -a; source ~/.cloudflare.env; set +a; "
        "curl -sS -H \"Authorization: Bearer ${CLOUDFLARE_API_TOKEN}\" "
        "https://api.cloudflare.com/client/v4/user/tokens/verify'"
    )
    raw = stdout.read().decode()
    try:
        import json

        ok = json.loads(raw).get("success") is True
    except json.JSONDecodeError:
        ok = False
    if ok:
        print("OK: token verified, ~/.cloudflare.env updated on 189")
        c.close()
        return 0
    print("FAIL: Cloudflare rejected this token (Invalid API Token / revoked).")
    print("Edit toolapi/cloudflare.local.env with a NEW cfat_ token from the dashboard, then re-run.")
    print("(Do not paste the token in chat.)")
    c.close()
    return 1


if __name__ == "__main__":
    sys.exit(main())
