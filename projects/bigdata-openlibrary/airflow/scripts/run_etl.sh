#!/usr/bin/env bash
set -euo pipefail

PHASE="${1:-}"
PROJECT_DIR="${PROJECT_DIR:-/opt/airflow/project}"
cd "$PROJECT_DIR"

source ./entorno.sh

ol_detectar_java
ol_detectar_hadoop
ol_detectar_venv "pyspark"

export SPARK_LOCAL_IP="${SPARK_LOCAL_IP:-127.0.0.1}"
export SPARK_DRIVER_MEMORY="${SPARK_DRIVER_MEMORY:-2g}"
export OL_PARTICIONES="${OL_PARTICIONES:-8}"

mkdir -p data/bronze data/silver data/gold

case "$PHASE" in
  convert)
    faltan=0
    for nombre in authors works editions ratings reading-log; do
      [[ -f "data/$nombre.csv" ]] || faltan=1
    done
    if (( faltan )); then
      python3 dump/convertir_a_csv.py --todo dump/raw --salida data
    else
      echo "Los CSV de entrada ya existen en data/; no se reconvierten."
    fi
    ;;
  bronze)
    python3 etl/01_bronze.py
    ;;
  silver)
    python3 etl/02_silver.py
    ;;
  gold)
    python3 etl/03_gold.py
    ;;
  *)
    echo "Uso: $0 {convert|bronze|silver|gold}" >&2
    exit 2
    ;;
esac
