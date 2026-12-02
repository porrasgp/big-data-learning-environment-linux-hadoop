#!/usr/bin/env bash
set -euo pipefail

ACTION="${1:-check}"
PROJECT_DIR="${PROJECT_DIR:-/opt/airflow/project}"
WAIT_TIMEOUT="${WAIT_TIMEOUT:-180}"
N_MESSAGES="${N_MESSAGES:-3}"
SAMPLE_TIMEOUT_MS="${SAMPLE_TIMEOUT_MS:-90000}"

cd "$PROJECT_DIR"

compose() {
  podman-compose -f "$PROJECT_DIR/docker-compose.yml" "$@"
}

check_podman() {
  if ! command -v podman >/dev/null 2>&1; then
    echo "podman no está disponible en el contenedor de Airflow" >&2
    exit 1
  fi
  if ! podman info >/dev/null 2>&1; then
    echo "No puedo conectar con el socket de Podman." >&2
    echo "En el host ejecuta: systemctl --user enable --now podman.socket" >&2
    echo "Y revisa CONTAINER_HOST/DOCKER_HOST y el montaje del socket." >&2
    exit 1
  fi
}

topics() {
  podman exec kafka kafka-topics --bootstrap-server localhost:29092 --list
}

wait_healthy() {
  local deadline=$((SECONDS + WAIT_TIMEOUT))
  while (( SECONDS < deadline )); do
    if topics 2>/dev/null | grep -qx 'pokemon.battles' && \
       topics 2>/dev/null | grep -qx 'pokemon.alerts'; then
      if podman ps --format '{{.Names}}' | grep -qx 'producer' && \
         podman ps --format '{{.Names}}' | grep -qx 'spark-master' && \
         podman ps --format '{{.Names}}' | grep -qx 'spark-worker' && \
         podman ps --format '{{.Names}}' | grep -qx 'spark-job'; then
        echo "Stack Pokémon saludable: topics y contenedores base listos."
        return 0
      fi
    fi
    sleep 3
  done
  echo "Timeout esperando el stack de pokemon-streaming (${WAIT_TIMEOUT}s)." >&2
  podman ps --format 'table {{.Names}}\t{{.Status}}' >&2 || true
  return 1
}

verify_topics() {
  local list
  list="$(topics)"
  echo "$list"
  echo "$list" | grep -qx 'pokemon.battles'
  echo "$list" | grep -qx 'pokemon.alerts'
  echo "Topics pokemon.battles y pokemon.alerts presentes."
}

sample_alerts() {
  echo "Consumiendo ${N_MESSAGES} mensajes de pokemon.alerts (timeout ${SAMPLE_TIMEOUT_MS} ms)..."
  podman exec kafka kafka-console-consumer \
    --bootstrap-server localhost:29092 \
    --topic pokemon.alerts \
    --from-beginning \
    --max-messages "$N_MESSAGES" \
    --timeout-ms "$SAMPLE_TIMEOUT_MS"
  echo "Mensajes de alerta consumidos correctamente."
}

case "$ACTION" in
  check)
    check_podman
    echo "Conexión con Podman OK."
    ;;
  start)
    check_podman
    compose up --build -d
    ;;
  wait)
    check_podman
    wait_healthy
    ;;
  verify)
    check_podman
    verify_topics
    ;;
  sample)
    check_podman
    sample_alerts
    ;;
  stop)
    check_podman
    compose down
    ;;
  clean)
    check_podman
    compose down -v
    ;;
  *)
    echo "Uso: $0 {check|start|wait|verify|sample|stop|clean}" >&2
    exit 2
    ;;
esac
