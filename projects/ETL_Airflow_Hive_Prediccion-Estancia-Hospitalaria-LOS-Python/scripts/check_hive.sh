#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="${PROJECT_DIR:-$(cd "$(dirname "$0")/.." && pwd)}"
cd "$PROJECT_DIR"

if command -v spark-sql >/dev/null 2>&1; then
  spark-sql -e "SHOW DATABASES" >/dev/null
  echo "Hive disponible vía Spark SQL."
  exit 0
fi

if command -v hive >/dev/null 2>&1; then
  hive -e "SHOW DATABASES" >/dev/null
  echo "Hive disponible."
  exit 0
fi

if command -v beeline >/dev/null 2>&1; then
  beeline -u jdbc:hive2://localhost:10000 -e "SHOW DATABASES" >/dev/null
  echo "Hive disponible vía Beeline."
  exit 0
fi

echo "No encuentro ni 'hive' ni 'beeline' en PATH." >&2
echo "Instala el cliente de Hive o configura un metastore accesible." >&2
exit 1
