#!/usr/bin/env bash
# Formatea (si hace falta) y arranca HDFS.

bigdata_hdfs_running() {
  hdfs dfs -ls / >/dev/null 2>&1
}

bigdata_ensure_hdfs() {
  local nn="$BIGDATA_HDFS_ROOT/namenode"

  if [[ ! -f "$nn/current/VERSION" ]]; then
    log "HDFS: no hay metadata; formateando NameNode en $nn ..."
    hdfs namenode -format -nonInteractive >/dev/null 2>&1 || {
      warn "falló el formateo del NameNode"; return 1; }
  fi

  if ! bigdata_hdfs_running; then
    log "HDFS: arrancando NameNode y DataNode..."
    hdfs --daemon start namenode >/dev/null 2>&1 || true
    hdfs --daemon start datanode >/dev/null 2>&1 || true
    local _i
    for _i in $(seq 1 30); do
      bigdata_hdfs_running && break
      sleep 2
    done
  fi

  if ! bigdata_hdfs_running; then
    warn "HDFS no responde. Revisa $HADOOP_HOME/logs"
    return 1
  fi

  hdfs dfsadmin -safemode leave >/dev/null 2>&1 || true
  hdfs dfs -mkdir -p /user/hdoop /tmp /user/hive/warehouse >/dev/null 2>&1 || true
  ok "HDFS: operativo en $(hdfs getconf -confKey fs.defaultFS)"
}
