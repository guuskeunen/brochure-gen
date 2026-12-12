#!/usr/bin/env bash
# Start the API (:8000) and the UI (:5173) together. Ctrl+C stops both.
set -euo pipefail
cd "$(dirname "$0")/.."

[ -d frontend/node_modules ] || (cd frontend && npm install)

uv run uvicorn src.main:app --port 8000 --reload --reload-dir src &
API_PID=$!
trap 'kill $API_PID 2>/dev/null' EXIT

cd frontend && npx vite --port 5173
