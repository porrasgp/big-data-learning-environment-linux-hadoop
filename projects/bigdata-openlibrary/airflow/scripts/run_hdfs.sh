#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="${PROJECT_DIR:-/opt/airflow/project}"
FECHA="${OL_FECHA:-$(date +%F)}"
cd "$PROJECT_DIR"

source ./entorno.sh

ol_detectar_hadoop
ol_asegurar_hdfs

bash hdfs/cargar_gold.sh "$FECHA"
bash hdfs/reportar_hdfs.sh
