#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="${PROJECT_DIR:-/opt/airflow/projects}"
cd "$PROJECT_DIR"

test -d output/predictions || {
  echo "Falta output/predictions" >&2
  exit 1
}
test -d output/model || {
  echo "Falta output/model" >&2
  exit 1
}

echo "Salidas del modelo:"
# Consume toda la salida para no provocar SIGPIPE con `set -o pipefail`.
find output -maxdepth 2 -type f -print | sort | awk 'NR <= 20 { print }'
