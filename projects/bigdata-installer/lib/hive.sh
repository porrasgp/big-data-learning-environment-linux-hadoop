#!/usr/bin/env bash
# Instalación opcional de Apache Hive real (con Java 11 y metastore Derby local).
# El comando "hive" del stack usa Spark SQL por defecto; Hive real queda
# disponible con BIGDATA_HIVE_MODE=hive.

bigdata_detect_hive() {
  local cand
  if [[ -n "${HIVE_HOME:-}" && -x "$HIVE_HOME/bin/hive" ]]; then
    echo "$HIVE_HOME"; return 0
  fi
  for cand in \
    "$BIGDATA_TOOLS_DIR/hive" \
    "$BIGDATA_TOOLS_DIR"/apache-hive-* ; do
    [[ -n "$cand" && -x "$cand/bin/hive" ]] && { echo "$cand"; return 0; }
  done
  return 1
}

bigdata_install_hive() {
  local archive="$BIGDATA_DOWNLOADS/apache-hive-${HIVE_VERSION}-bin.tar.gz" found
  download "$HIVE_URL" "$archive" || return 1
  extract_tgz "$archive" "$BIGDATA_TOOLS_DIR" || return 1
  found="$(latest_dir "$BIGDATA_TOOLS_DIR" 'apache-hive-*' || true)"
  [[ -n "$found" ]] || return 1
  link_tool "$found" "$BIGDATA_TOOLS_DIR/hive"
  echo "$BIGDATA_TOOLS_DIR/hive"
}

bigdata_configure_hive() {
  local conf="$HIVE_HOME/conf"
  local metastore="$BIGDATA_TOOLS_DIR/hive/metastore_db"
  local warehouse="$BIGDATA_HDFS_ROOT/user/hive/warehouse"
  # No crear metastore_db: Derby falla si el directorio ya existe sin esquema.
  mkdir -p "$conf"

  cat > "$conf/hive-site.xml" <<XML
<?xml version="1.0"?>
<configuration>
  <property><name>hive.metastore.warehouse.dir</name><value>/user/hive/warehouse</value></property>
  <property><name>javax.jdo.option.ConnectionURL</name><value>jdbc:derby:;databaseName=$metastore;create=true</value></property>
  <property><name>javax.jdo.option.ConnectionDriverName</name><value>org.apache.derby.jdbc.EmbeddedDriver</value></property>
  <property><name>datanucleus.schema.autoCreateAll</name><value>true</value></property>
  <property><name>hive.metastore.schema.verification</name><value>false</value></property>
  <property><name>hive.server2.enable.doAs</name><value>false</value></property>
</configuration>
XML

  cat > "$conf/hive-env.sh" <<ENV
export JAVA_HOME="${JAVA11_HOME:-$JAVA_HOME}"
export HADOOP_HOME="$HADOOP_HOME"
export HIVE_HOME="$HIVE_HOME"
export HIVE_CONF_DIR="$conf"
export HADOOP_CONF_DIR="$HADOOP_CONF_DIR"
ENV

  if [[ ! -f "$metastore/service.properties" ]]; then
    log "inicializando esquema del metastore Derby en $metastore ..."
    (
      cd "$BIGDATA_TOOLS_DIR"
      JAVA_HOME="${JAVA11_HOME:-$JAVA_HOME}" \
        "$HIVE_HOME/bin/schematool" -dbType derby -initSchema
    ) >&2 || warn "no pude inicializar el metastore de Hive"
  fi
}

bigdata_ensure_hive() {
  local found
  found="$(bigdata_detect_hive || true)"
  if [[ -z "$found" ]]; then
    log "Hive no encontrado: instalando Apache Hive $HIVE_VERSION ..."
    bigdata_ensure_java11 || { warn "Hive real omitido (sin Java 11)"; return 0; }
    found="$(bigdata_install_hive || true)"
  fi
  if [[ -z "$found" ]]; then
    warn "no pude instalar Hive real; se usará Spark SQL como comando hive"
    return 0
  fi
  HIVE_HOME="$found"; export HIVE_HOME
  # Enlace estable tools/hive (lo usan metastore_db y hive-site.xml).
  if [[ "$found" != "$BIGDATA_TOOLS_DIR/hive" ]]; then
    link_tool "$found" "$BIGDATA_TOOLS_DIR/hive"
  fi
  export PATH="$HIVE_HOME/bin:$PATH"
  bigdata_configure_hive
  ok "Hive real: $HIVE_HOME"
}
