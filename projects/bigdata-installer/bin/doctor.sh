#!/usr/bin/env bash
# Comprueba el estado del stack instalado.
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIGDATA_TOOLS_DIR="${BIGDATA_TOOLS_DIR:-$(dirname "$HERE")/tools}"
BIGDATA_ENV_FILE="${BIGDATA_ENV_FILE:-$BIGDATA_TOOLS_DIR/env.sh}"

if [[ -f "$BIGDATA_ENV_FILE" ]]; then
  # shellcheck disable=SC1090
  source "$BIGDATA_ENV_FILE"
else
  echo "No existe $BIGDATA_ENV_FILE. Ejecuta install.sh primero." >&2
  exit 1
fi

ok=0
bad=0

check() {
  local name="$1"; shift
  if "$@" >/dev/null 2>&1; then
    printf '  [ok]   %s\n' "$name"
    ok=$((ok + 1))
  else
    printf '  [fail] %s\n' "$name"
    bad=$((bad + 1))
  fi
}

echo "== BigData stack =="
echo "  tools: $BIGDATA_TOOLS_DIR"
echo "  env:   $BIGDATA_ENV_FILE"
echo
echo "== Herramientas =="
check "Java 17 ($JAVA_HOME)" java -version
check "Hadoop ($HADOOP_HOME)" hdfs version
check "Spark ($SPARK_HOME)" spark-submit --version
check "hive (wrapper, Spark SQL)" bash -c 'd=$(mktemp -d); cd "$d"; hive -e "SHOW DATABASES"; rc=$?; cd /; rm -rf "$d"; exit $rc'
if [[ -n "${HIVE_HOME:-}" ]]; then
  check "Hive real (Beeline embebido)" bash -c 'd=$(mktemp -d); cd "$d"; BIGDATA_HIVE_MODE=hive hive -e "SHOW DATABASES"; rc=$?; cd /; rm -rf "$d"; exit $rc'
fi
if [[ -n "${PGBIN:-}" ]]; then
  check "PostgreSQL ($PGBIN)" "$PGBIN/pg_isready" -h "${PGHOST:-localhost}" -p "${PGPORT:-5432}"
fi
if [[ -n "${AIRFLOW_VENV:-}" && -x "$AIRFLOW_VENV/bin/airflow" ]]; then
  check "Airflow ($AIRFLOW_VENV)" "$AIRFLOW_VENV/bin/airflow" version
fi

echo
echo "== Servicios =="
check "HDFS responde" hdfs dfs -ls /
if [[ -n "${PGBIN:-}" ]]; then
  check "PostgreSQL responde" "$PGBIN/pg_isready" -h "${PGHOST:-localhost}" -p "${PGPORT:-5432}"
fi

echo
printf 'Resumen: %d ok, %d fallos\n' "$ok" "$bad"
[[ "$bad" -eq 0 ]]
