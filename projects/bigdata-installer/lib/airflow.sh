#!/usr/bin/env bash
# Instala Apache Airflow en un venv dedicado. Cada proyecto define su propio
# AIRFLOW_HOME, base de datos y puerto; este venv solo aporta los binarios.

bigdata_ensure_airflow() {
  local venv="$BIGDATA_TOOLS_DIR/venv-airflow"
  local pyver constraints

  if [[ -x "$venv/bin/airflow" ]]; then
    ok "Airflow ya instalado: $venv/bin/airflow"
    AIRFLOW_VENV="$venv"; export AIRFLOW_VENV
    return 0
  fi

  bigdata_ensure_python || return 1
  pyver="$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
  constraints="https://raw.githubusercontent.com/apache/airflow/constraints-${AIRFLOW_VERSION}/constraints-${pyver}.txt"

  bigdata_ensure_venv "$venv" || return 1
  log "instalando Apache Airflow ${AIRFLOW_VERSION} (puede tardar varios minutos)..."
  if ! "$venv/bin/python3" -m pip install \
      "apache-airflow==${AIRFLOW_VERSION}" \
      --constraint "$constraints"; then
    warn "no pude instalar Airflow ${AIRFLOW_VERSION} con Python ${pyver}"
    return 0
  fi

  AIRFLOW_VENV="$venv"; export AIRFLOW_VENV
  ok "Airflow: $venv/bin/airflow"
}
