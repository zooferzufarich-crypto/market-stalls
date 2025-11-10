#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
BACKEND_DIR="${REPO_ROOT}/backend"
VENV_DIR="${BACKEND_DIR}/.venv"

if [ ! -d "${VENV_DIR}" ]; then
  echo "Virtual environment not found. Run scripts/setup_backend.sh first."
  exit 1
fi

source "${VENV_DIR}/bin/activate"
cd "${BACKEND_DIR}"

uvicorn app.main:app --host 0.0.0.0 --port 8000
