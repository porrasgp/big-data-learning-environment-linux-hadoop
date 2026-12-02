#!/usr/bin/env bash
# Instalador idempotente del stack de big data.
#
# Uso:
#   ./install.sh                  # instala todo (Hive, PostgreSQL, Airflow incluidos)
#   ./install.sh --minimal        # solo Java, Hadoop/HDFS y Spark
#   ./install.sh --without-hive
#   ./install.sh --without-postgres
#   ./install.sh --without-airflow
#   ./install.sh --doctor         # comprueba el estado sin instalar
#
# Variables útiles:
#   BIGDATA_TOOLS_DIR   (por defecto ./tools dentro de bigdata-installer)
#   BIGDATA_HDFS_ROOT   (por defecto tools/hdfs)
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "$HERE/lib/common.sh"
# shellcheck source=config/versions.env
source "$HERE/config/versions.env"
# shellcheck source=lib/java.sh
source "$HERE/lib/java.sh"
# shellcheck source=lib/hadoop.sh
source "$HERE/lib/hadoop.sh"
# shellcheck source=lib/hdfs.sh
source "$HERE/lib/hdfs.sh"
# shellcheck source=lib/spark.sh
source "$HERE/lib/spark.sh"
# shellcheck source=lib/hive.sh
source "$HERE/lib/hive.sh"
# shellcheck source=lib/python.sh
source "$HERE/lib/python.sh"
# shellcheck source=lib/postgres.sh
source "$HERE/lib/postgres.sh"
# shellcheck source=lib/airflow.sh
source "$HERE/lib/airflow.sh"

DO_HIVE=1
DO_PG=1
DO_AIRFLOW=1
ACTION=install

usage() {
  sed -n '2,20p' "$0" | sed 's/^# \{0,1\}//'
}

for arg in "$@"; do
  case "$arg" in
    --minimal)        DO_HIVE=0; DO_PG=0; DO_AIRFLOW=0 ;;
    --without-hive)   DO_HIVE=0 ;;
    --without-postgres) DO_PG=0 ;;
    --without-airflow)  DO_AIRFLOW=0 ;;
    --doctor)         ACTION=doctor ;;
    -h|--help)        usage; exit 0 ;;
    *) die "opción desconocida: $arg (usa --help)" ;;
  esac
done

if [[ "$ACTION" == "doctor" ]]; then
  exec "$HERE/bin/doctor.sh"
fi

log "herramientas en: $BIGDATA_TOOLS_DIR"
log "datos HDFS en:    $BIGDATA_HDFS_ROOT"

bigdata_ensure_java17
bigdata_ensure_hadoop
bigdata_ensure_hdfs
bigdata_ensure_spark
bigdata_ensure_python

if (( DO_HIVE )); then
  bigdata_ensure_hive
fi
if (( DO_PG )); then
  bigdata_ensure_postgres
fi
if (( DO_AIRFLOW )); then
  bigdata_ensure_airflow
fi

mkdir -p "$BIGDATA_TOOLS_DIR/bin"
ln -sfn "$HERE/bin/hive" "$BIGDATA_TOOLS_DIR/bin/hive"
if [[ -n "${AIRFLOW_VENV:-}" && -x "$AIRFLOW_VENV/bin/airflow" ]]; then
  ln -sfn "$AIRFLOW_VENV/bin/airflow" "$BIGDATA_TOOLS_DIR/bin/airflow"
fi

write_env

echo
ok "instalación terminada"
echo "  Java:      ${JAVA_HOME:-no}"
echo "  Hadoop:    ${HADOOP_HOME:-no}"
echo "  Spark:     ${SPARK_HOME:-no}"
echo "  Hive:      ${HIVE_HOME:-no}"
echo "  Postgres:  ${PGBIN:-no}"
echo "  Airflow:   ${AIRFLOW_VENV:-no}"
echo
echo "Activa el entorno en cualquier terminal con:"
echo "  source $BIGDATA_ENV_FILE"
echo
echo "Comprueba el estado con:"
echo "  $HERE/install.sh --doctor"
