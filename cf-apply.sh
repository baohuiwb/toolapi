#!/bin/bash
set -a
source ~/.cloudflare.env
set +a
exec python3 ~/toolapi/cloudflare_ai_rules.py
