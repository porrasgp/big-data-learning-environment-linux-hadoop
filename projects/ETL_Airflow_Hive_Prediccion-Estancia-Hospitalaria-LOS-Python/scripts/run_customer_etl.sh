#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="${PROJECT_DIR:-$(cd "$(dirname "$0")/.." && pwd)}"
cd "$PROJECT_DIR"

if ! command -v spark-submit >/dev/null 2>&1; then
  echo "No encuentro 'spark-submit' en PATH. Exporta SPARK_HOME y añade \$SPARK_HOME/bin." >&2
  exit 1
fi

spark-submit --master "local[2]" spark_jobs/customer_etl.py
