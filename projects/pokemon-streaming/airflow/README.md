# `airflow/` — ciclo de vida de pokemon-streaming

Airflow no ejecuta el stream infinito como una tarea. Lo que hace es arrancar,
comprobar y detener el stack de `pokemon-streaming`, que sigue gestionado por
`podman-compose`.

| Archivo | Función |
|---|---|
| `Dockerfile` | Airflow 2.10.5 + cliente Podman + `podman-compose` |
| `docker-compose.yml` | PostgreSQL de metadatos, webserver, scheduler y socket de Podman |
| `dags/pokemon_streaming_control.py` | DAG `pokemon_streaming_control` |
| `scripts/pokemon_control.sh` | Wrapper de `check/start/wait/verify/sample/stop/clean` |

## Requisito previo: socket de Podman

En el host:

```bash
systemctl --user enable --now podman.socket
```

El compose monta `${XDG_RUNTIME_DIR:-/run/user/1000}/podman` en
`/run/podman` y configura `CONTAINER_HOST`/`DOCKER_HOST`. Si tu UID no es 1000,
exporta `AIRFLOW_UID` y revisa la ruta del socket.

## Arranque

```bash
cd projects/pokemon-streaming/airflow
AIRFLOW_UID=$(id -u) docker compose up --build -d
```

- Interfaz: <http://localhost:8082>
- Usuario: `admin`
- Contraseña: `admin` por defecto; cámbiala con `AIRFLOW_ADMIN_PASSWORD`.

## DAG `pokemon_streaming_control`

| Acción (`action`) | Flujo |
|---|---|
| `start` | Comprueba Podman → `podman-compose up --build -d` → espera salud → verifica topics → consume alertas |
| `verify` | Comprueba Podman → espera salud → verifica topics → consume alertas |
| `stop` | Comprueba Podman → `podman-compose down` |
| `clean` | Comprueba Podman → `podman-compose down -v` (borra checkpoints y datos de Kafka) |

Parámetros:

- `action`: `start`, `verify`, `stop` o `clean`.
- `n_messages`: número de alertas de ejemplo a consumir (por defecto 3).

El DAG es manual (`schedule=None`), con `catchup=False` y `max_active_runs=1`.

## Comandos útiles

```bash
docker compose ps
docker compose logs -f airflow-scheduler
docker compose exec airflow-scheduler airflow dags list
docker compose exec airflow-scheduler airflow dags trigger pokemon_streaming_control \
  --conf '{"action":"start","n_messages":3}'
docker compose exec airflow-scheduler airflow dags trigger pokemon_streaming_control \
  --conf '{"action":"stop"}'
```

Para ver los contenedores del stack:

```bash
podman ps --format 'table {{.Names}}\t{{.Status}}'
podman logs -f spark-job
```

## Notas

- El puerto 8082 evita chocar con el Airflow de `Prediccion...` (8080) y con
  Spark Master (8080). Si ejecutas varios Airflow a la vez, revisa los puertos.
- `sample_alerts` puede fallar si aún no hay alertas en el topic; aumenta
  `n_messages`/el timeout o usa `action=verify` después de dejar correr el stream.
- El DAG no mantiene viva ninguna tarea de streaming: el `spark-job` sigue
  corriendo en su contenedor hasta que ejecutes `stop` o `clean`.
