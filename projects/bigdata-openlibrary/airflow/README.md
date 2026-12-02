# `airflow/` — orquestación de bigdata-openlibrary

Airflow ejecuta el pipeline Medallion del proyecto en tareas separadas. No
reimplementa la lógica: llama a los scripts de `etl/`, `hdfs/`, `postgres/` y
`sql/` a través de los wrappers de `scripts/`.

| Archivo | Función |
|---|---|
| `Dockerfile` | Airflow 2.10.5 + Java 17 + Hadoop 3.5 + Spark 3.5.3 + venv del proyecto |
| `docker-compose.yml` | PostgreSQL de metadatos, inicialización, webserver y scheduler |
| `requirements.txt` | `pyspark`, `psycopg` y `reportlab` para el venv del proyecto |
| `dags/openlibrary_medallion.py` | DAG `openlibrary_medallion` |
| `scripts/` | Wrappers que cargan `entorno.sh` y lanzan cada fase |
| `runtime/` | Datos persistentes de HDFS y PostgreSQL (no versionar) |

## Arranque

```bash
cd projects/bigdata-openlibrary/airflow
AIRFLOW_UID=$(id -u) docker compose up --build -d
```

En esta máquina, si `docker` está emulado con Podman, usa los mismos comandos o
`podman-compose`.

- Interfaz: <http://localhost:8081>
- Usuario: `admin`
- Contraseña: `admin` por defecto; cámbiala con `AIRFLOW_ADMIN_PASSWORD`.

La primera vez tarda porque descarga Airflow, Java, Hadoop, Spark y las
dependencias del venv. Después, Airflow detecta todo con `entorno.sh`.

## DAG `openlibrary_medallion`

| Tarea | Qué hace |
|---|---|
| `preflight` | Detecta Java, Hadoop, PySpark y PostgreSQL |
| `convert_dumps` | Convierte `dump/raw/*.tsv.gz` si faltan los CSV |
| `bronze` | Ejecuta `etl/01_bronze.py` |
| `silver` | Ejecuta `etl/02_silver.py` |
| `gold` | Ejecuta `etl/03_gold.py` |
| `publish_hdfs` | Publica el gold en HDFS (`hdfs/cargar_gold.sh`) |
| `load_postgres` | Carga el esquema estrella en PostgreSQL |
| `verify_postgres` | Ejecuta `sql/verificar.sql` y `sql/consultas.sql` |

Parámetros al lanzar el DAG:

- `fecha`: fecha del snapshot HDFS; vacía usa la fecha actual.
- `skip_hdfs`: `true` para no publicar en HDFS.
- `skip_postgres`: `true` para no cargar PostgreSQL.
- `reiniciar`: `true` para recrear el esquema antes de cargar.

El DAG es manual (`schedule=None`), con `catchup=False` y `max_active_runs=1`.

## Comandos útiles

```bash
docker compose ps
docker compose logs -f airflow-scheduler
docker compose exec airflow-scheduler airflow dags list
docker compose exec airflow-scheduler airflow dags trigger openlibrary_medallion
docker compose exec airflow-scheduler airflow dags list-runs -d openlibrary_medallion
```

Detener:

```bash
docker compose down
docker compose down -v   # borra también la base de metadatos de Airflow
```

Los datos de HDFS y del PostgreSQL del proyecto quedan en `airflow/runtime/`.
Para borrarlos, elimina esas carpetas con el stack parado.

## Notas

- HDFS y el PostgreSQL del proyecto se arrancan dentro del contenedor del
  scheduler mediante `entorno.sh`; los datos se guardan en volúmenes locales.
- El PostgreSQL de metadatos de Airflow es otro servicio y no publica puerto.
- El puerto 8081 evita chocar con el Airflow de `Prediccion...` (8080).
- El proyecto usa `pyspark==3.5.3`, alineado con la versión de Spark de los
  proyectos hospitalarios.
