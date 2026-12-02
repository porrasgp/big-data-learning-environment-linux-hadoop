#!/usr/bin/env bash
# Carga el entorno generado por el instalador.
# Uso: source /ruta/a/bigdata-installer/bin/env.sh

_BIGDATA_BIN="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIGDATA_TOOLS_DIR="${BIGDATA_TOOLS_DIR:-$(dirname "$_BIGDATA_BIN")/tools}"
BIGDATA_ENV_FILE="${BIGDATA_ENV_FILE:-$BIGDATA_TOOLS_DIR/env.sh}"

if [[ -f "$BIGDATA_ENV_FILE" ]]; then
  # shellcheck disable=SC1090
  source "$BIGDATA_ENV_FILE"
else
  echo "No existe $BIGDATA_ENV_FILE. Ejecuta primero bigdata-installer/install.sh" >&2
  return 1 2>/dev/null || exit 1
fi
