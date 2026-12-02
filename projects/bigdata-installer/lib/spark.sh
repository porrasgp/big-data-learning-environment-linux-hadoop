#!/usr/bin/env bash
# Instalación de Spark 3.5 con soporte Hadoop 3.

bigdata_detect_spark() {
  local cand
  if [[ -n "${SPARK_HOME:-}" && -x "$SPARK_HOME/bin/spark-submit" ]]; then
    echo "$SPARK_HOME"; return 0
  fi
  for cand in \
    "$BIGDATA_TOOLS_DIR/spark" \
    "$BIGDATA_TOOLS_DIR"/spark-3* ; do
    [[ -n "$cand" && -x "$cand/bin/spark-submit" ]] && { echo "$cand"; return 0; }
  done
  if have spark-submit; then
    dirname "$(dirname "$(readlink -f "$(command -v spark-submit)")")"
    return 0
  fi
  return 1
}

bigdata_install_spark() {
  local archive="$BIGDATA_DOWNLOADS/spark-${SPARK_VERSION}-bin-hadoop3.tgz" found
  download "$SPARK_URL" "$archive" || return 1
  extract_tgz "$archive" "$BIGDATA_TOOLS_DIR" || return 1
  found="$(latest_dir "$BIGDATA_TOOLS_DIR" 'spark-3*' || true)"
  [[ -n "$found" ]] || return 1
  link_tool "$found" "$BIGDATA_TOOLS_DIR/spark"
  echo "$BIGDATA_TOOLS_DIR/spark"
}

bigdata_configure_spark() {
  local conf="$SPARK_HOME/conf"
  mkdir -p "$conf" "$BIGDATA_HDFS_ROOT/tmp"
  cat > "$conf/spark-env.sh" <<ENV
export JAVA_HOME="$JAVA_HOME"
export HADOOP_HOME="$HADOOP_HOME"
export HADOOP_CONF_DIR="$HADOOP_CONF_DIR"
export SPARK_LOCAL_IP="${SPARK_LOCAL_IP:-127.0.0.1}"
ENV

  # Memoria del driver (en modo local, driver y executor comparten la JVM).
  # Con 1 GB por defecto, RandomForest sobre 500k filas agota el heap.
  # Va en spark-defaults.conf porque desde Python la JVM ya está arrancada.
  local defaults="$conf/spark-defaults.conf"
  if [[ ! -f "$defaults" ]] || grep -q "Generado por bigdata-installer" "$defaults"; then
    cat > "$defaults" <<'DEFAULTS'
# Generado por bigdata-installer (borra esta línea para conservar tus cambios).
spark.driver.memory 4g
DEFAULTS
  fi

  # Salida limpia para spark-sql/hive. Solo se reemplaza si es el nuestro
  # (lleva la marca); si el usuario tiene su propio log4j2.properties, se respeta.
  local log4j="$conf/log4j2.properties"
  if [[ ! -f "$log4j" ]] || grep -q "Generado por bigdata-installer" "$log4j"; then
    cat > "$log4j" <<'LOG4J'
# Generado por bigdata-installer: salida limpia para spark-sql/hive.
# Para ver todos los mensajes de Spark, cambia rootLogger.level a INFO.
# Si editas este archivo, borra la línea de arriba (Generado por...): el instalador no lo reescribirá.
rootLogger.level = WARN
rootLogger.appenderRef.console.ref = console

appender.console.type = Console
appender.console.name = console
appender.console.target = SYSTEM_ERR
appender.console.layout.type = PatternLayout
appender.console.layout.pattern = %d{yy/MM/dd HH:mm:ss} %p %c{1}: %m%n

# Avisos conocidos e inofensivos en este entorno.
logger.nativecode.name = org.apache.hadoop.util.NativeCodeLoader
logger.nativecode.level = ERROR
logger.hiveconf.name = org.apache.hadoop.hive.conf
logger.hiveconf.level = ERROR
logger.objectstore.name = org.apache.hadoop.hive.metastore.ObjectStore
logger.objectstore.level = ERROR
logger.sessionstate.name = org.apache.hadoop.hive.ql.session.SessionState
logger.sessionstate.level = ERROR
LOG4J
  fi
}

bigdata_ensure_spark() {
  local found
  found="$(bigdata_detect_spark || true)"
  if [[ -z "$found" ]]; then
    log "Spark no encontrado: instalando..."
    found="$(bigdata_install_spark || true)"
  fi
  [[ -n "$found" ]] || die "no pude instalar Spark"
  SPARK_HOME="$found"; export SPARK_HOME
  export PATH="$SPARK_HOME/bin:$PATH"
  bigdata_configure_spark
  ok "Spark: $SPARK_HOME"
}
