# Manual de ejecución manual — Predicción de estancia hospitalaria

Pipeline de Machine Learning con Spark MLlib: convierte el Excel en CSV, lo sube
a HDFS (si está disponible), entrena un Random Forest y guarda predicciones y
modelo.

## 1. Requisitos

- Python 3.9+ y Java 17.
- `pandas`, `openpyxl` y `pyspark==3.5.3`.
- Hadoop/HDFS opcional; sin HDFS el proyecto funciona en local.
- Para la parte de Airflow: Docker o Podman con Compose.

Todos los comandos parten de la raíz del proyecto:

```bash
cd projects/Prediccion-Estancia-Hospitalaria-LOS-Python
```

## 2. Preparar el entorno Python

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install pandas openpyxl pyspark==3.5.3
```

## 3. Convertir el Excel y subirlo a HDFS

```bash
python xlsx_to_hdfs_pipeline.py
```

Qué hace:

1. Busca archivos `.xlsx` en `Data/`.
2. Convierte cada uno a `Data/<nombre>.csv`.
3. Si existe el comando `hdfs`, crea `/user/hdoop/hospital/input` y sube el CSV.
4. Si no existe, deja el CSV en local y avisa.

Salida esperada:

```text
Found 1 Excel files
Processing: hospital_covid_data.xlsx
Rows: 500000
CSV created: .../Data/hospital_covid_data.csv
Uploaded to HDFS: hospital_covid_data.csv
```

## 4. Entrenar el modelo

### Opción A: con HDFS

```bash
spark-submit App.py
```

Lee de `hdfs:///user/hdoop/hospital/input/hospital_covid_data.csv` y escribe en
`/user/hdoop/hospital/output/predictions` y `/user/hdoop/hospital/output/model`.

### Opción B: sin HDFS

```bash
spark-submit App.py
```

Si `hdfs` no está en el `PATH`, `App.py` lee
`Data/hospital_covid_data.csv` y escribe en `output/predictions` y
`output/model` dentro del proyecto. También puedes forzar rutas:

```bash
HOSPITAL_INPUT=/ruta/entrada.csv \
HOSPITAL_OUTPUT=/ruta/predicciones \
HOSPITAL_MODEL=/ruta/modelo \
spark-submit App.py
```

## 5. Resultado esperado

El script imprime:

- Filas de entrenamiento y de prueba (80/20, semilla 42).
- Una muestra de 20 predicciones.
- Métricas `RMSE`, `MAE` y `R2`.

Además guarda:

| Ruta local | Contenido |
|---|---|
| `output/predictions/` | CSV con `Stay (in days)` y `prediction` |
| `output/model/` | Pipeline de Spark MLlib serializado |

## 6. Ejecutar con Airflow

La carpeta `airflow/` contiene una imagen con Java 17 y Spark 3.5.3, más un
webserver, un scheduler y PostgreSQL.

```bash
cd airflow
docker compose up --build -d
```

En esta máquina, si `docker compose` está emulado con Podman, usa los mismos
comandos; si falla por permisos, revisa el UID:

```bash
AIRFLOW_UID=$(id -u) docker compose up --build -d
```

Abre <http://localhost:8080> y entra con `admin` / `admin`.

El DAG se llama `hospital_ml_pipeline` y tiene tres tareas:

1. `upload_excel_hdfs`: ejecuta `xlsx_to_hdfs_pipeline.py`.
2. `train_model`: ejecuta `spark-submit App.py`.
3. `verify_output`: comprueba que existen `output/predictions` y `output/model`.

El DAG es manual (`schedule=None`), con `catchup=False` y
`max_active_runs=1`. Actívalo o lánzalo desde la interfaz:

```bash
docker compose exec airflow-scheduler airflow dags trigger hospital_ml_pipeline
docker compose exec airflow-scheduler airflow dags list-runs -d hospital_ml_pipeline
```

Dentro del contenedor no hay cliente HDFS, así que el pipeline usa el modo
local: genera el CSV en `/opt/airflow/projects/Data/` y entrena desde ahí.
Los wrappers están en `airflow/scripts/`.

Para ver logs:

```bash
docker compose logs -f airflow-scheduler
docker compose logs -f airflow-webserver
```

Detener:

```bash
docker compose down
```

Borrar también la base de Airflow:

```bash
docker compose down -v
```

> Si ya tienes un PostgreSQL local usando el puerto 5432, el servicio
> `postgres` de este compose no podrá arrancar. Detén el PostgreSQL local o
> cambia el mapeo `5432:5432` en `airflow/docker-compose.yml`.

## 7. Repetir desde cero

```bash
rm -rf output
python xlsx_to_hdfs_pipeline.py
spark-submit App.py
```

Para HDFS:

```bash
hdfs dfs -rm -r -f /user/hdoop/hospital/output/predictions
hdfs dfs -rm -r -f /user/hdoop/hospital/output/model
```

## 8. Problemas frecuentes

| Síntoma | Causa probable | Solución |
|---|---|---|
| `ModuleNotFoundError: pandas` | Se usa el Python del sistema | Activa el venv o instala las dependencias |
| `Path does not exist` | Falta el CSV o la ruta HDFS | Ejecuta primero `xlsx_to_hdfs_pipeline.py` |
| `Java gateway process exited` | Java no está configurado | Exporta `JAVA_HOME` y comprueba `java -version` |
| El DAG no aparece | Airflow no montó `dags/` | Revisa los volúmenes de `airflow/docker-compose.yml` |
| El puerto 8080 está ocupado | Otro servicio usa ese puerto | Cambia el mapeo en el compose |
| El puerto 5432 está ocupado | PostgreSQL local activo | Detén el servicio local o cambia el mapeo |
| La primera ejecución tarda | Se descargan Spark y dependencias | Espera a que termine el build |

## 9. Documentación relacionada

- [`README.md`](README.md): explicación del modelo y del flujo.
- [`Data/README.md`](Data/README.md): dataset y columnas.
- [`airflow/README.md`](airflow/README.md): servicios y arranque de Airflow.
- [`airflow/dags/README.md`](airflow/dags/README.md): DAG y tareas.
