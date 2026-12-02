#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="${PROJECT_DIR:-/opt/airflow/project}"
cd "$PROJECT_DIR"

source ./entorno.sh

ol_detectar_venv "psycopg"
ol_detectar_pg
ol_asegurar_postgres

"$PGBIN/psql" -v ON_ERROR_STOP=1 -d "$PGDATABASE" -f sql/verificar.sql
"$PGBIN/psql" -v ON_ERROR_STOP=1 -d "$PGDATABASE" -f sql/consultas.sql > /tmp/consultas.out 2>&1
echo "Consultas de ejemplo guardadas en /tmp/consultas.out"
