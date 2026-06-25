#!/usr/bin/env python3
"""Sync management portal (189:8400): inventory, scripts catalog, script files."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import paramiko

ROOT = Path(__file__).resolve().parents[2]  # e:\devapp
TAPI = ROOT / "toolapi"
ENV_FILE = TAPI / "deploy.local.env"
MANIFEST = ROOT / "scripts-manifest.json"
REMOTE_WWW = "vps-manager/www"
REMOTE_SERVICES = f"{REMOTE_WWW}/services"
REMOTE_SCRIPTS = f"{REMOTE_SERVICES}/scripts"


def load_env() -> dict[str, str]:
    env: dict[str, str] = {}
    if not ENV_FILE.is_file():
        return env
    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env


def collect_script_files(manifest: dict) -> list[tuple[Path, str]]:
    """Return (local_path, remote_relative_path) for each script in manifest."""
    out: list[tuple[Path, str]] = []
    seen: set[str] = set()
    for cat in manifest.get("categories", []):
        for s in cat.get("scripts", []):
            rel = s.get("file", "")
            if not rel or rel in seen:
                continue
            seen.add(rel)
            local = ROOT / rel.replace("/", os.sep)
            if local.is_file():
                # remote: services/scripts/toolapi/ops/foo.sh
                remote = f"{REMOTE_SCRIPTS}/{rel.replace(chr(92), '/')}"
                out.append((local, remote))
            else:
                print(f"WARN missing: {local}")
    return out


def main() -> int:
    env = load_env()
    jump = env.get("JUMP", "wzm@192.168.199.189")
    password = env.get("JUMP_PASS", "")
    if "@" not in jump:
        print("Set JUMP in deploy.local.env")
        return 1
    user, host = jump.split("@", 1)

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    script_files = collect_script_files(manifest)

    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    print(f"Connecting {jump} ...")
    client.connect(host, username=user, password=password, timeout=30)

    def ssh(cmd: str) -> None:
        _, stdout, stderr = client.exec_command(cmd, timeout=120)
        out = stdout.read().decode("utf-8", errors="replace")
        err = stderr.read().decode("utf-8", errors="replace")
        code = stdout.channel.recv_exit_status()
        if out.strip():
            print(out.rstrip())
        if code != 0:
            print(err, file=sys.stderr)
            raise RuntimeError(f"ssh failed ({code}): {cmd[:80]}")

    ssh(f"mkdir -p ~/{REMOTE_SERVICES} ~/{REMOTE_SCRIPTS}/toolapi ~/{REMOTE_SCRIPTS}/vps-manager")

    sftp = client.open_sftp()

    def put(local: Path, remote: str) -> None:
        rpath = f"/home/{user}/{remote}"
        rdir = os.path.dirname(rpath).replace("\\", "/")
        try:
            sftp.stat(rdir)
        except FileNotFoundError:
            ssh(f"mkdir -p {rdir}")
        sftp.put(str(local), rpath)
        print(f"  + {local.name} → ~/{remote}")

    # Portal pages
    pages = [
        (ROOT / "vps-services.html", f"{REMOTE_SERVICES}/vps-services.html"),
        (ROOT / "vps-services.json", f"{REMOTE_SERVICES}/vps-services.json"),
        (ROOT / "scripts-manifest.json", f"{REMOTE_SERVICES}/scripts-manifest.json"),
        (ROOT / "scripts.html", f"{REMOTE_SERVICES}/scripts.html"),
    ]
    index = ROOT / "vps-manager" / "www" / "index.html"
    if index.is_file():
        pages.append((index, f"{REMOTE_WWW}/index.html"))

    print("Uploading portal pages ...")
    for local, remote in pages:
        if local.is_file():
            put(local, remote)
        else:
            print(f"  SKIP missing {local}")

    print(f"Uploading {len(script_files)} script files ...")
    for local, remote in script_files:
        put(local, remote)

    sftp.close()

    # Link from portal index if needed
    ssh(
        f"IDX=~/{REMOTE_WWW}/index.html; "
        "grep -q 'scripts.html' \"$IDX\" 2>/dev/null || "
        "sed -i 's|</body>|<p style=\"margin-top:1.5rem;font-size:.9rem\">"
        "<a href=\"/services/vps-services.html\">VPS 服务清单</a> · "
        "<a href=\"/services/scripts.html\">运维脚本</a> · "
        "<a href=\"https://toolapi.org/index.html\" target=\"_blank\">ToolAPI</a>"
        "</p></body>|' \"$IDX\" 2>/dev/null || true"
    )

    print("\nDone:")
    print("  http://192.168.199.189:8400/")
    print("  http://192.168.199.189:8400/services/vps-services.html")
    print("  http://192.168.199.189:8400/services/scripts.html")
    client.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
