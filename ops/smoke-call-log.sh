#!/bin/bash
set -euo pipefail
exec python3 "$(dirname "$0")/smoke-call-log.py"
