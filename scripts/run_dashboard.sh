#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

PYTHON_EXECUTABLE="${PYTHON_EXECUTABLE:-python}"
STREAMLIT_PORT="${STREAMLIT_PORT:-8501}"

if [[ ! -f "data/gold/mart_pipeline_health.csv" ]]; then
  echo "==> Pipeline outputs missing; running pipeline first"
  "$PYTHON_EXECUTABLE" -m src.pipeline
fi

if "$PYTHON_EXECUTABLE" - "$STREAMLIT_PORT" <<'PY'
import sys
import urllib.request

port = int(sys.argv[1])
try:
    with urllib.request.urlopen(f"http://localhost:{port}", timeout=2) as response:
        raise SystemExit(0 if 200 <= response.status < 500 else 1)
except Exception:
    raise SystemExit(1)
PY
then
  echo "==> Streamlit dashboard is already running at http://localhost:${STREAMLIT_PORT}"
  exit 0
fi

if "$PYTHON_EXECUTABLE" - "$STREAMLIT_PORT" <<'PY'
import socket
import sys

port = int(sys.argv[1])
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
    sock.settimeout(0.5)
    raise SystemExit(0 if sock.connect_ex(("127.0.0.1", port)) == 0 else 1)
PY
then
  echo "Port ${STREAMLIT_PORT} is already in use by another process. Set STREAMLIT_PORT=8502 or stop the existing process." >&2
  exit 1
fi

echo "==> Starting Streamlit dashboard on http://localhost:${STREAMLIT_PORT}"
"$PYTHON_EXECUTABLE" -m streamlit run streamlit_app/app.py --server.port "$STREAMLIT_PORT"
