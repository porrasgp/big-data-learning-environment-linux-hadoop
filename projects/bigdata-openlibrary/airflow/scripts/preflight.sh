#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="${PROJECT_DIR:-/opt/airflow/project}"
cd "$PROJECT_DIR"

source ./entorno.sh

ol_detectar_java
ol_detectar_hadoop
ol_detectar_venv "pyspark"
ol_detectar_pg

ol_resumen_entorno
echo "  PySpark:  $("$VENV/bin/python3" -c 'import pyspark; print(pyspark.__version__)')"
echo "  Proyecto: $PROJECT_DIR"
