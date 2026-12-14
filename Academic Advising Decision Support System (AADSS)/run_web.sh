#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
echo "Menjalankan AADSS Web Lokal (Prime Intellect x HIMSI UNAIR) di http://127.0.0.1:8000 ..."
exec python3 -m uvicorn web.server:app --host 127.0.0.1 --port 8000
