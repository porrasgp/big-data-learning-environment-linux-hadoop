#!/usr/bin/env bash
# Utilidades comunes del instalador. Se carga con source desde install.sh.
set -euo pipefail

BIGDATA_REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BIGDATA_TOOLS_DIR="${BIGDATA_TOOLS_DIR:-$BIGDATA_REPO/tools}"
BIGDATA_DOWNLOADS="${BIGDATA_DOWNLOADS:-$BIGDATA_TOOLS_DIR/downloads}"
BIGDATA_LOG_DIR="${BIGDATA_LOG_DIR:-$BIGDATA_TOOLS_DIR/logs}"
BIGDATA_ENV_FILE="${BIGDATA_ENV_FILE:-$BIGDATA_TOOLS_DIR/env.sh}"
BIGDATA_HDFS_ROOT="${BIGDATA_HDFS_ROOT:-$BIGDATA_TOOLS_DIR/hdfs}"
BIGDATA_USER="${BIGDATA_USER:-$(id -un)}"

mkdir -p "$BIGDATA_TOOLS_DIR" "$BIGDATA_DOWNLOADS" "$BIGDATA_LOG_DIR"

if [[ -t 1 ]]; then
  C_RESET=$'\033[0m'; C_BOLD=$'\033[1m'; C_GREEN=$'\033[32m'
  C_YELLOW=$'\033[33m'; C_RED=$'\033[31m'; C_BLUE=$'\033[34m'
else
  C_RESET=""; C_BOLD=""; C_GREEN=""; C_YELLOW=""; C_RED=""; C_BLUE=""
fi

log()  { printf '%s[bigdata]%s %s\n' "$C_BLUE" "$C_RESET" "$*" >&2; }
ok()   { printf '%s[  ok   ]%s %s\n' "$C_GREEN" "$C_RESET" "$*" >&2; }
warn() { printf '%s[ warn  ]%s %s\n' "$C_YELLOW" "$C_RESET" "$*" >&2; }
err()  { printf '%s[ error ]%s %s\n' "$C_RED" "$C_RESET" "$*" >&2; }
die()  { err "$*"; exit 1; }

have() { command -v "$1" >/dev/null 2>&1; }

download() {
  local url="$1" dest="$2"
  if [[ -s "$dest" ]]; then
    ok "ya descargado: $(basename "$dest")"
    return 0
  fi
  mkdir -p "$(dirname "$dest")"
  log "descargando $(basename "$dest") ..."
  if ! curl -fL --retry 3 -o "$dest.part" "$url"; then
    rm -f "$dest.part"
    err "no pude descargar $url"
    return 1
  fi
  mv "$dest.part" "$dest"
}

extract_tgz() {
  local archive="$1" dest="$2"
  mkdir -p "$dest"
  log "extrayendo $(basename "$archive") en $dest ..."
  tar -xzf "$archive" -C "$dest"
}

latest_dir() {
  local parent="$1" pattern="$2"
  find "$parent" -maxdepth 1 -type d -name "$pattern" 2>/dev/null | sort -V | tail -n 1
}

link_tool() {
  local target="$1" link="$2"
  [[ -n "$target" ]] || return 1
  ln -sfn "$target" "$link"
}

write_env() {
  local tmp="$BIGDATA_ENV_FILE.tmp"
  {
    echo "# Generado por bigdata-installer. Fuente: source $BIGDATA_ENV_FILE"
    echo "# No editar a mano: vuelve a ejecutar install.sh."
    echo "export BIGDATA_TOOLS_DIR=\"$BIGDATA_TOOLS_DIR\""
    echo "export BIGDATA_HDFS_ROOT=\"$BIGDATA_HDFS_ROOT\""
    if [[ -n "${JAVA_HOME:-}" ]]; then echo "export JAVA_HOME=\"$JAVA_HOME\""; fi
    if [[ -n "${JAVA11_HOME:-}" ]]; then echo "export JAVA11_HOME=\"$JAVA11_HOME\""; fi
    if [[ -n "${HADOOP_HOME:-}" ]]; then echo "export HADOOP_HOME=\"$HADOOP_HOME\""; fi
    if [[ -n "${HADOOP_CONF_DIR:-}" ]]; then echo "export HADOOP_CONF_DIR=\"$HADOOP_CONF_DIR\""; fi
    if [[ -n "${SPARK_HOME:-}" ]]; then echo "export SPARK_HOME=\"$SPARK_HOME\""; fi
    if [[ -n "${HIVE_HOME:-}" ]]; then echo "export HIVE_HOME=\"$HIVE_HOME\""; fi
    if [[ -n "${PGBIN:-}" ]]; then echo "export PGBIN=\"$PGBIN\""; fi
    if [[ -n "${PGDATA:-}" ]]; then echo "export PGDATA=\"$PGDATA\""; fi
    if [[ -n "${PGHOST:-}" ]]; then echo "export PGHOST=\"$PGHOST\""; fi
    if [[ -n "${PGPORT:-}" ]]; then echo "export PGPORT=\"$PGPORT\""; fi
    if [[ -n "${PGUSER:-}" ]]; then echo "export PGUSER=\"$PGUSER\""; fi
    if [[ -n "${PGDATABASE:-}" ]]; then echo "export PGDATABASE=\"$PGDATABASE\""; fi
    if [[ -n "${AIRFLOW_VENV:-}" ]]; then echo "export AIRFLOW_VENV=\"$AIRFLOW_VENV\""; fi
    # No se añade el bin de ningún venv: su python3 taparía el del sistema.
    # airflow se expone mediante un enlace en tools/bin (lo crea install.sh).
    printf 'export PATH="%s/bin%s%s%s%s%s${PATH:+:$PATH}"\n' \
      "$BIGDATA_TOOLS_DIR" \
      "${JAVA_HOME:+:$JAVA_HOME/bin}" \
      "${HADOOP_HOME:+:$HADOOP_HOME/bin:$HADOOP_HOME/sbin}" \
      "${SPARK_HOME:+:$SPARK_HOME/bin}" \
      "${HIVE_HOME:+:$HIVE_HOME/bin}" \
      "${PGBIN:+:$PGBIN}"
  } > "$tmp"
  mv "$tmp" "$BIGDATA_ENV_FILE"
  chmod +x "$BIGDATA_ENV_FILE"
  ok "entorno escrito en $BIGDATA_ENV_FILE"
}
