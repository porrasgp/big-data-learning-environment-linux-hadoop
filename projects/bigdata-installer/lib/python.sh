#!/usr/bin/env bash
# Utilidades de Python: verifica python3, venv y pip.

bigdata_ensure_python() {
  have python3 || die "falta python3 en el sistema"
  python3 -c 'import sys; assert sys.version_info >= (3, 9)' || \
    die "se requiere Python 3.9 o superior"
  if ! python3 -m venv --help >/dev/null 2>&1; then
    die "falta el módulo venv de Python (instala python3-venv)"
  fi
  ok "Python: $(python3 --version 2>&1)"
}

bigdata_venv_valid() {
  local venv="$1" modules="${2:-}"
  [[ -n "$venv" && -x "$venv/bin/python3" ]] || return 1
  [[ -z "$modules" ]] || "$venv/bin/python3" -c "import $modules" >/dev/null 2>&1
}

bigdata_ensure_venv() {
  local venv="$1" modules="${2:-}"
  if bigdata_venv_valid "$venv" "$modules"; then
    ok "venv listo: $venv"
    return 0
  fi
  log "creando venv $venv ..."
  python3 -m venv "$venv" >&2 || return 1
  "$venv/bin/python3" -m pip install --upgrade pip >&2 || true
}
