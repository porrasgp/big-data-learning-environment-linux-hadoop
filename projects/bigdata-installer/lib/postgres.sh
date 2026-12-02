#!/usr/bin/env bash
# PostgreSQL local aislado en el directorio de herramientas (sin sudo).

bigdata_find_pg() {
  local cand
  if [[ -n "${PGBIN:-}" && -x "$PGBIN/psql" && -x "$PGBIN/initdb" ]]; then
    echo "$PGBIN"; return 0
  fi
  if have psql && have initdb; then
    dirname "$(command -v psql)"; return 0
  fi
  for cand in "$BIGDATA_TOOLS_DIR"/venv-pg/lib/python*/site-packages/pgserver/pginstall/bin; do
    [[ -x "$cand/psql" && -x "$cand/initdb" ]] && { echo "$cand"; return 0; }
  done
  return 1
}

bigdata_install_pg() {
  local venv="$BIGDATA_TOOLS_DIR/venv-pg"
  bigdata_ensure_venv "$venv" "pgserver" || return 1
  if ! "$venv/bin/python3" -c "import pgserver" >/dev/null 2>&1; then
    log "instalando binarios de PostgreSQL (pgserver)..."
    "$venv/bin/python3" -m pip install pgserver >&2 || return 1
  fi
  bigdata_find_pg
}

bigdata_ensure_postgres() {
  local bin
  bin="$(bigdata_find_pg || true)"
  if [[ -z "$bin" ]]; then
    log "PostgreSQL no encontrado: instalando..."
    bin="$(bigdata_install_pg || true)"
  fi
  [[ -n "$bin" ]] || { warn "no pude instalar PostgreSQL"; return 0; }
  PGBIN="$bin"; export PGBIN

  PGUSER="${PGUSER:-$BIGDATA_USER}"
  PGHOST="${PGHOST:-localhost}"
  PGPORT="${PGPORT:-5432}"
  PGDATABASE="${PGDATABASE:-$PGUSER}"
  PGDATA="${PGDATA:-$BIGDATA_TOOLS_DIR/pgdata}"

  if [[ ! -f "$PGDATA/PG_VERSION" ]]; then
    log "inicializando PGDATA en $PGDATA ..."
    mkdir -p "$PGDATA"
    "$PGBIN/initdb" -D "$PGDATA" -U "$PGUSER" \
      --auth-local=trust --auth-host=trust >/dev/null || {
        warn "no pude inicializar PGDATA"; return 0; }
  fi

  if ! "$PGBIN/pg_isready" -h "$PGHOST" -p "$PGPORT" >/dev/null 2>&1; then
    log "arrancando PostgreSQL en $PGPORT ..."
    "$PGBIN/pg_ctl" -D "$PGDATA" -l "$BIGDATA_LOG_DIR/postgres.log" \
      -o "-p $PGPORT -k /tmp" start >/dev/null 2>&1 || true
    sleep 2
  fi

  if ! "$PGBIN/pg_isready" -h "$PGHOST" -p "$PGPORT" >/dev/null 2>&1; then
    warn "PostgreSQL no responde; revisa $BIGDATA_LOG_DIR/postgres.log"
    return 0
  fi

  if ! "$PGBIN/psql" -h "$PGHOST" -U "$PGUSER" -d postgres -tAc 'SELECT 1' >/dev/null 2>&1; then
    "$PGBIN/psql" -h "$PGHOST" -U postgres -d postgres -tAc \
      "SELECT 1 FROM pg_roles WHERE rolname='$PGUSER'" 2>/dev/null | grep -q 1 || \
      "$PGBIN/psql" -h "$PGHOST" -U postgres -d postgres -c \
        "CREATE ROLE \"$PGUSER\" LOGIN SUPERUSER" >/dev/null 2>&1 || true
  fi
  if ! "$PGBIN/psql" -h "$PGHOST" -U "$PGUSER" -d "$PGDATABASE" -tAc 'SELECT 1' >/dev/null 2>&1; then
    "$PGBIN/createdb" -h "$PGHOST" -U "$PGUSER" "$PGDATABASE" >/dev/null 2>&1 || true
  fi

  export PGBIN PGDATA PGHOST PGPORT PGUSER PGDATABASE
  export PATH="$PGBIN:$PATH"
  ok "PostgreSQL: $PGHOST:$PGPORT ($PGUSER/$PGDATABASE)"
}
