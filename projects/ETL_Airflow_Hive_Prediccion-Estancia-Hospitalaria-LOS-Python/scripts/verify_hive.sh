#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="${PROJECT_DIR:-$(cd "$(dirname "$0")/.." && pwd)}"
cd "$PROJECT_DIR"

if command -v spark-sql >/dev/null 2>&1; then
  spark-sql -e "SELECT department, count(*) AS filas FROM hospital_db.covid_cleaned GROUP BY department"
elif command -v hive >/dev/null 2>&1; then
  hive -e "SELECT department, count(*) AS filas FROM hospital_db.covid_cleaned GROUP BY department"
else
  echo "No encuentro 'spark-sql' ni 'hive' para verificar la tabla." >&2
  exit 1
fi
