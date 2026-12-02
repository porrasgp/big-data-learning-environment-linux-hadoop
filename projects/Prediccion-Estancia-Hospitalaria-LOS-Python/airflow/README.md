# `airflow/` — orquestación con Docker

Entorno de Airflow que ejecuta el pipeline del proyecto: primero convierte el
Excel y luego entrena el modelo con Spark.

| Archivo | Función |
|---|---|
| `Dockerfile` | Airflow 2.10.5 + Java 17 + Spark 3.5.3 + dependencias Python |
| `docker-compose.yml` | PostgreSQL, inicialización, webserver y scheduler |
| `requirements.txt` | `streamlit`, `pandas`, `plotly`, `requests`, `openpyxl` |
| `dags/` | DAG `hospital_ml_pipeline` |
| `scripts/` | Wrappers de conversión, entrenamiento y verificación |
| `plugins/` | Carpeta de plugins de Airflow (vacía, solo `.gitkeep`) |
| `logs/` | Logs generados por Airflow (no versionar contenido) |

## Arranque

```bash
cd projects/Prediccion-Estancia-Hospitalaria-LOS-Python/airflow
AIRFLOW_UID=$(id -u) docker compose up --build -d
```

La primera vez tarda porque descarga la imagen de Airflow, Java y Spark.

Interfaz: <http://localhost:8080> · usuario `admin` / contraseña `admin`.

Para ver el estado:

```bash
docker compose ps
docker compose logs -f airflow-scheduler
```

Detener:

```bash
docker compose down
docker compose down -v   # borra también la base de Airflow
```

## Volúmenes

El compose monta:

| Host | Contenedor |
|---|---|
| `./dags` | `/opt/airflow/dags` |
| `./scripts` | `/opt/airflow/scripts` |
| `./logs` | `/opt/airflow/logs` |
| `./plugins` | `/opt/airflow/plugins` |
| `../` | `/opt/airflow/projects` |

Por eso los wrappers pueden ejecutar
`/opt/airflow/projects/xlsx_to_hdfs_pipeline.py` y
`/opt/airflow/projects/App.py`.

## DAG `hospital_ml_pipeline`

| Tarea | Qué hace |
|---|---|
| `upload_excel_hdfs` | Convierte el Excel a CSV y lo sube a HDFS si existe |
| `train_model` | Ejecuta `spark-submit App.py` |
| `verify_output` | Comprueba `output/predictions` y `output/model` |

El DAG es manual (`schedule=None`), con `catchup=False` y
`max_active_runs=1`. Lánzalo desde la interfaz o con:

```bash
docker compose exec airflow-scheduler airflow dags trigger hospital_ml_pipeline
docker compose exec airflow-scheduler airflow dags list-runs -d hospital_ml_pipeline
```

## Advertencias

- El servicio PostgreSQL publica el puerto 5432. Si ya tienes otro PostgreSQL
  local, cambia el mapeo o detén el servicio.
- Dentro del contenedor no hay cliente HDFS: el pipeline usa el CSV local y
  guarda las predicciones en `output/`.
- Cambia las credenciales de Airflow y PostgreSQL fuera de un entorno de
  práctica.

El DAG se explica en [`dags/README.md`](dags/README.md) y el procedimiento
completo en [`../MANUAL_EJECUCION.md`](../MANUAL_EJECUCION.md).
