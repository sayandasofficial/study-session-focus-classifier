#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$ROOT_DIR/.venv311"
MODEL_FILE="$ROOT_DIR/backend/model.pkl"
FRONTEND_DIST="$ROOT_DIR/frontend/dist/index.html"
APP_PORT="${PORT:-5000}"

if ! command -v python3.11 >/dev/null 2>&1; then
  echo "Error: python3.11 is required but was not found on your system."
  exit 1
fi

if ! command -v npm >/dev/null 2>&1; then
  echo "Error: npm is required but was not found on your system."
  exit 1
fi

if [ ! -d "$VENV_DIR" ]; then
  echo "Creating Python 3.11 virtual environment..."
  python3.11 -m venv "$VENV_DIR"
fi

source "$VENV_DIR/bin/activate"

if ! python -c "import flask, pandas, numpy, sklearn" >/dev/null 2>&1; then
  echo "Installing Python dependencies..."
  pip install --upgrade pip
  pip install -r "$ROOT_DIR/requirements.txt"
fi

if [ ! -f "$MODEL_FILE" ]; then
  echo "Training ML model..."
  python "$ROOT_DIR/backend/train_model.py"
fi

if [ ! -d "$ROOT_DIR/frontend/node_modules" ]; then
  echo "Installing frontend dependencies..."
  (cd "$ROOT_DIR/frontend" && npm install)
fi

if [ ! -f "$FRONTEND_DIST" ]; then
  echo "Building frontend..."
  (cd "$ROOT_DIR/frontend" && npm run build)
fi

if command -v lsof >/dev/null 2>&1; then
  while lsof -iTCP:"$APP_PORT" -sTCP:LISTEN >/dev/null 2>&1; do
    APP_PORT=$((APP_PORT + 1))
  done
fi

echo "Starting app at http://127.0.0.1:${APP_PORT}"
PORT="$APP_PORT" exec python "$ROOT_DIR/app.py"
