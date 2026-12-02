#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="${PROJECT_DIR:-/opt/airflow/project}"
REINICIAR="${REINICIAR:-1}"
cd "$PROJECT_DIR"

source ./entorno.sh

ol_detectar_venv "psycopg"
ol_detectar_pg
ol_asegurar_postgres
ol_asegurar_roles_pg

args=()
case "${REINICIAR,,}" in
  1|true|yes|si|sí) args=(--reiniciar) ;;
esac

"$VENV/bin/python3" postgres/cargar_gold.py "${args[@]}"
