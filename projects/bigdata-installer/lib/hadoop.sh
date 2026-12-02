#!/usr/bin/env bash
# Instalación y configuración de Hadoop (HDFS + YARN básicos).

bigdata_detect_hadoop() {
  local cand
  if [[ -n "${HADOOP_HOME:-}" && -x "$HADOOP_HOME/bin/hdfs" ]]; then
    echo "$HADOOP_HOME"; return 0
  fi
  for cand in \
    "$BIGDATA_TOOLS_DIR/hadoop" \
    "$BIGDATA_TOOLS_DIR"/hadoop-3* ; do
    [[ -n "$cand" && -x "$cand/bin/hdfs" ]] && { echo "$cand"; return 0; }
  done
  if have hdfs; then
    dirname "$(dirname "$(readlink -f "$(command -v hdfs)")")"
    return 0
  fi
  return 1
}

bigdata_install_hadoop() {
  local archive="$BIGDATA_DOWNLOADS/hadoop-${HADOOP_VERSION}.tar.gz" found
  download "$HADOOP_URL" "$archive" || return 1
  extract_tgz "$archive" "$BIGDATA_TOOLS_DIR" || return 1
  found="$(latest_dir "$BIGDATA_TOOLS_DIR" 'hadoop-3*' || true)"
  [[ -n "$found" ]] || return 1
  link_tool "$found" "$BIGDATA_TOOLS_DIR/hadoop"
  echo "$BIGDATA_TOOLS_DIR/hadoop"
}

bigdata_configure_hadoop() {
  local conf="$HADOOP_HOME/etc/hadoop"
  local nn="$BIGDATA_HDFS_ROOT/namenode" dn="$BIGDATA_HDFS_ROOT/datanode"
  mkdir -p "$conf" "$nn" "$dn"

  cat > "$conf/core-site.xml" <<XML
<?xml version="1.0"?>
<configuration>
  <property><name>fs.defaultFS</name><value>hdfs://localhost:8020</value></property>
  <property><name>hadoop.tmp.dir</name><value>$BIGDATA_HDFS_ROOT/tmp</value></property>
</configuration>
XML

  cat > "$conf/hdfs-site.xml" <<XML
<?xml version="1.0"?>
<configuration>
  <property><name>dfs.replication</name><value>1</value></property>
  <property><name>dfs.namenode.name.dir</name><value>file://$nn</value></property>
  <property><name>dfs.datanode.data.dir</name><value>file://$dn</value></property>
</configuration>
XML

  cat > "$conf/mapred-site.xml" <<XML
<?xml version="1.0"?>
<configuration>
  <property><name>mapreduce.framework.name</name><value>yarn</value></property>
</configuration>
XML

  cat > "$conf/yarn-site.xml" <<XML
<?xml version="1.0"?>
<configuration>
  <property><name>yarn.nodemanager.aux-services</name><value>mapreduce_shuffle</value></property>
  <property><name>yarn.nodemanager.env-whitelist</name><value>JAVA_HOME,HADOOP_COMMON_HOME,HADOOP_HDFS_HOME,HADOOP_CONF_DIR,CLASSPATH_PREPEND_DISTCACHE,HADOOP_YARN_HOME,HADOOP_HOME,PATH,LANG,TZ,HADOOP_MAPRED_HOME</value></property>
</configuration>
XML

  cat > "$conf/hadoop-env.sh" <<ENV
export JAVA_HOME="$JAVA_HOME"
export HADOOP_HOME="$HADOOP_HOME"
export HADOOP_CONF_DIR="$conf"
ENV

  HADOOP_CONF_DIR="$conf"; export HADOOP_CONF_DIR
  export HADOOP_HOME_WARN_SUPPRESS=1
}

bigdata_ensure_hadoop() {
  local found
  found="$(bigdata_detect_hadoop || true)"
  if [[ -z "$found" ]]; then
    log "Hadoop no encontrado: instalando..."
    found="$(bigdata_install_hadoop || true)"
  fi
  [[ -n "$found" ]] || die "no pude instalar Hadoop"
  HADOOP_HOME="$found"; export HADOOP_HOME
  export PATH="$HADOOP_HOME/bin:$HADOOP_HOME/sbin:$PATH"
  bigdata_configure_hadoop
  ok "Hadoop: $HADOOP_HOME"
}
