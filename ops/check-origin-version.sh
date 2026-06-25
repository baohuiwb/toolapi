#!/bin/bash
set -euo pipefail
echo "=== Origin (localhost hub) ==="
curl -sS "http://127.0.0.1:8000/discover.json" | python3 -c "import sys,json; d=json.load(sys.stdin); print('origin discover', d.get('version'))"
curl -sS "http://127.0.0.1:8000/.well-known/mcp/server-card.json" | python3 -c "import sys,json; d=json.load(sys.stdin); print('origin server-card keys', list(d.keys())[:8]); print('version field', d.get('version') or d.get('serverInfo',{}).get('version'))"
echo "=== CF env ==="
if [[ -f ~/.cloudflare.env ]]; then echo "cloudflare.env exists"; grep -c CLOUDFLARE ~/.cloudflare.env || true; else echo "MISSING ~/.cloudflare.env"; fi
