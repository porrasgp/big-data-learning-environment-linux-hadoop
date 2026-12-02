#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="${PROJECT_DIR:-$(cd "$(dirname "$0")/.." && pwd)}"
cd "$PROJECT_DIR"

if command -v spark-sql >/dev/null 2>&1; then
  spark-sql -f hive/create_tables.sql
elif command -v hive >/dev/null 2>&1; then
  hive -f hive/create_tables.sql
elif command -v beeline >/dev/null 2>&1; then
  beeline -u jdbc:hive2://localhost:10000 -f hive/create_tables.sql
else
  echo "No encuentro 'hive' ni 'beeline' para crear la tabla." >&2
  exit 1
fi
