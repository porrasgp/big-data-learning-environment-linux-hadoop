#!/usr/bin/env bash
# Detección e instalación de Java 17 (stack) y Java 11 (Hive real, opcional).

_java_major() {
  local home="$1"
  [[ -x "$home/bin/java" ]] || return 1
  "$home/bin/java" -version 2>&1 | grep -oE 'version "[0-9]+' | grep -oE '[0-9]+' | head -1
}

bigdata_detect_java() {
  local major="$1" cand jh
  if [[ -n "${JAVA_HOME:-}" && "$(_java_major "$JAVA_HOME" || true)" == "$major" ]]; then
    echo "$JAVA_HOME"; return 0
  fi
  if [[ "$major" == "11" && -n "${JAVA11_HOME:-}" && "$(_java_major "$JAVA11_HOME" || true)" == "11" ]]; then
    echo "$JAVA11_HOME"; return 0
  fi
  for cand in \
    "$BIGDATA_TOOLS_DIR/jdk$major" \
    "$BIGDATA_TOOLS_DIR/jdk" \
    "$BIGDATA_TOOLS_DIR"/jdk-${major}* \
    "$BIGDATA_TOOLS_DIR"/amazon-corretto-${major}* \
    "$BIGDATA_TOOLS_DIR"/jdk-* \
    "$BIGDATA_TOOLS_DIR"/amazon-corretto-* ; do
    if [[ -n "$cand" && -x "$cand/bin/java" && "$(_java_major "$cand" || true)" == "$major" ]]; then
      echo "$cand"; return 0
    fi
  done
  if have java; then
    jh="$(dirname "$(dirname "$(readlink -f "$(command -v java)")")")"
    if [[ "$(_java_major "$jh" || true)" == "$major" ]]; then echo "$jh"; return 0; fi
  fi
  return 1
}

bigdata_install_java() {
  local major="$1" url="$2" archive link_name found
  archive="$BIGDATA_DOWNLOADS/jdk${major}.tar.gz"
  download "$url" "$archive" || return 1
  extract_tgz "$archive" "$BIGDATA_TOOLS_DIR" || return 1
  found="$(latest_dir "$BIGDATA_TOOLS_DIR" "jdk-${major}*" || true)"
  [[ -n "$found" ]] || found="$(latest_dir "$BIGDATA_TOOLS_DIR" "amazon-corretto-${major}*" || true)"
  [[ -n "$found" ]] || return 1
  link_name="$BIGDATA_TOOLS_DIR/jdk${major}"
  link_tool "$found" "$link_name"
  echo "$link_name"
}

bigdata_ensure_java17() {
  local found
  found="$(bigdata_detect_java 17 || true)"
  if [[ -z "$found" ]]; then
    log "Java 17 no encontrado: instalando..."
    found="$(bigdata_install_java 17 "$JAVA_URL" || true)"
  fi
  [[ -n "$found" ]] || die "no pude instalar Java 17"
  JAVA_HOME="$found"; export JAVA_HOME
  export PATH="$JAVA_HOME/bin:$PATH"
  ok "Java 17: $JAVA_HOME"
}

bigdata_ensure_java11() {
  local found
  found="$(bigdata_detect_java 11 || true)"
  if [[ -z "$found" ]]; then
    log "Java 11 no encontrado (necesario para Hive real): instalando..."
    found="$(bigdata_install_java 11 "$JAVA11_URL" || true)"
  fi
  if [[ -z "$found" ]]; then
    warn "no pude instalar Java 11; Hive real no estará disponible"
    return 1
  fi
  JAVA11_HOME="$found"; export JAVA11_HOME
  ok "Java 11: $JAVA11_HOME"
}
