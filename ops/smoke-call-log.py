#!/usr/bin/env python3
"""Smoke REST calls on 3 nodes via SSH (run on 189)."""
import json
import subprocess

CALLS = [
    ("hub", "140.246.38.7", "hash_md5", '{"text":"detail-test-1"}'),
    ("hub", "140.246.38.7", "hash_md5", '{"text":"detail-test-2"}'),
    (
        "json",
        "101.91.211.160",
        "json_schema_validate",
        '{"data":"{\\"a\\":1}","schema":"{\\"type\\":\\"object\\"}"}',
    ),
]

for site, ip, name, args in CALLS:
    payload = json.dumps({"name": name, "arguments": json.loads(args)})
    curl = (
        "curl -sS --max-time 15 -X POST http://127.0.0.1:8080/api/v1/tools/call "
        "-H 'Content-Type: application/json' "
        "-H 'User-Agent: portal-smoke/1.0' "
        f"-H 'X-Forwarded-For: 203.0.113.{ip.split('.')[-1]}' "
        f"-d '{payload}'"
    )
    cmd = [
        "ssh",
        "-F",
        "/dev/null",
        "-o",
        "StrictHostKeyChecking=no",
        f"root@{ip}",
        curl,
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    ok = '"result"' in (r.stdout or "")
    print(f"{site} {name}: {'OK' if ok else 'FAIL'} {(r.stdout or r.stderr)[:100]}")

print("=== hub call_log tail ===")
r = subprocess.run(
    [
        "ssh",
        "-F",
        "/dev/null",
        "-o",
        "StrictHostKeyChecking=no",
        "root@140.246.38.7",
        "cat /opt/toolapi/data/call_log.json",
    ],
    capture_output=True,
    text=True,
    timeout=20,
)
if r.stdout:
    d = json.loads(r.stdout)
    for e in (d.get("entries") or [])[-3:]:
        print(json.dumps(e, ensure_ascii=False))
