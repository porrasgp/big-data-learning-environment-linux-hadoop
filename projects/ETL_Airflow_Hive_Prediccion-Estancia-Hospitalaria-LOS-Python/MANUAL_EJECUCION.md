# Manual de ejecución manual — ETL Airflow + Hive + Spark

Orquesta con Airflow un job de Spark que limpia el dataset hospitalario y lo
guarda en Hive como tabla Parquet.

## 1. Requisitos

- Java 17 y Spark 3.5 con soporte de Hive (`spark-submit`, `spark-sql`).
- Hadoop/HDFS si quieres usar la ruta distribuida; el job tiene un modo local.
- Hive 4 con metastore accesible o un `hive-site.xml` configurado para Spark.
- Airflow 2.10+ o 3.x con `LocalExecutor`.
- El CSV de entrada del proyecto hermano:
  `projects/Prediccion-Estancia-Hospitalaria-LOS-Python/Data/hospital_covid_data.csv`.

Todos los comandos parten de la raíz de este proyecto:

```bash
cd projects/ETL_Airflow_Hive_Prediccion-Estancia-Hospitalaria-LOS-Python
```

## 2. Preparar la entrada

### Opción A: HDFS disponible

```bash
hdfs dfs -mkdir -p /user/hdoop/hospital/input
hdfs dfs -put -f \
  ../Prediccion-Estancia-Hospitalaria-LOS-Python/Data/hospital_covid_data.csv \
  /user/hdoop/hospital/input/
```

El job usará `hdfs:///user/hdoop/hospital/input/hospital_covid_data.csv` cuando
encuentre el comando `hdfs` en el `PATH`.

### Opción B: sin HDFS

No hagas nada: si `hdfs` no está disponible, `spark_jobs/customer_etl.py` lee
directamente el CSV del proyecto hermano.

También puedes forzar otra ruta:

```bash
export HOSPITAL_INPUT=/ruta/al/hospital_covid_data.csv
```

## 3. Crear la tabla en Hive

```bash
hive -f hive/create_tables.sql
```

O con Beeline:

```bash
beeline -u jdbc:hive2://localhost:10000 -f hive/create_tables.sql
```

El DDL crea `hospital_db.covid_cleaned` con las columnas ya normalizadas y
`STORED AS PARQUET`. El job de Spark vuelve a crear la base si hace falta y
sobrescribe la tabla al escribir.

## 4. Ejecutar Spark a mano

```bash
spark-submit --master local[2] spark_jobs/customer_etl.py
```

Qué hace el job:

1. Lee el CSV (HDFS o local).
2. Renombra columnas al formato `snake_case`.
3. Convierte edad, habitaciones, personal, visitas, depósito y estancia.
4. Deduplica y elimina filas sin `patient_id` o `stay_in_days`.
5. Rellena categóricas con `Unknown` y numéricas con `0`.
6. Escribe `hospital_db.covid_cleaned` en modo `overwrite`.

Comprueba el resultado:

```bash
spark-sql -e "SELECT department, count(*) AS filas FROM hospital_db.covid_cleaned GROUP BY department"
```

## 5. Arrancar Airflow

Instala Airflow en un venv si no lo tienes:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install "apache-airflow>=2.10"
```

El `airflow.cfg` incluido tiene rutas absolutas de otra máquina. Para esta
máquina, sobrescribe la configuración con variables de entorno:

```bash
export AIRFLOW_HOME="$PWD"
export AIRFLOW__CORE__DAGS_FOLDER="$PWD/dags"
export AIRFLOW__CORE__EXECUTOR=LocalExecutor
export AIRFLOW__CORE__LOAD_EXAMPLES=False
export AIRFLOW__DATABASE__SQL_ALCHEMY_CONN="sqlite:///$PWD/airflow.db"
export AIRFLOW__LOGGING__BASE_LOG_FOLDER="$PWD/logs"
```

Inicializa la base:

```bash
airflow db migrate
```

Arranca los servicios. La forma más sencilla es:

```bash
airflow standalone
```

También puedes usar dos terminales. En Airflow 2.x el servidor web es
`airflow webserver`; en Airflow 3.x el comando es `airflow api-server`:

```bash
# Terminal 1 (Airflow 2.x)
airflow webserver --port 8080
# Terminal 1 (Airflow 3.x)
airflow api-server --port 8080

# Terminal 2
airflow scheduler
```

Abre <http://localhost:8080>. La configuración incluida define el usuario
`admin`; si usas `airflow standalone` o el gestor de autenticación simple, la
contraseña puede generarse en
`simple_auth_manager_passwords.json.generated` o mostrarse en la salida del
comando. Cámbiala fuera de un entorno de práctica.

## 6. Lanzar el DAG

El DAG `customer_etl_pipeline` tiene `schedule=None` y `catchup=False`: se lanza
a mano. Para programarlo, cambia `schedule=None` por `schedule="@daily"`.

```bash
airflow dags trigger customer_etl_pipeline
airflow dags list-runs -d customer_etl_pipeline
```

El DAG ejecuta:

```text
start → check_hive → create_hive_table → customer_etl → verify_hive → end
```

- `check_hive` comprueba que `hive` o `beeline` responden.
- `create_hive_table` ejecuta `hive/create_tables.sql`.
- `customer_etl` lanza `spark-submit spark_jobs/customer_etl.py`.
- `verify_hive` cuenta filas por departamento en `hospital_db.covid_cleaned`.

Los wrappers están en `scripts/`. `dags/customer_pipeline.py` calcula las rutas
a partir de la ubicación del DAG, así que no hay que editar rutas absolutas.

## 7. Resultado esperado

- Tabla `hospital_db.covid_cleaned` en Hive, formato Parquet.
- Una fila por paciente limpio, sin duplicados y con tipos numéricos correctos.
- Columnas normalizadas: `patient_id`, `stay_in_days`,
  `available_extra_rooms_in_hospital`, etc.

## 8. Repetir desde cero

```bash
# Borrar la tabla y volver a crearla
hive -e "DROP TABLE IF EXISTS hospital_db.covid_cleaned"
hive -f hive/create_tables.sql

# Volver a lanzar el job
spark-submit --master local[2] spark_jobs/customer_etl.py
```

## 9. Problemas frecuentes

| Síntoma | Causa probable | Solución |
|---|---|---|
| `Unable to instantiate HiveSessionState` | Spark no encuentra el metastore | Configura `hive-site.xml` o arranca Hive antes del job |
| `Path does not exist` | CSV de entrada ausente | Revisa la ruta HDFS o `HOSPITAL_INPUT` |
| El DAG no aparece | `dags_folder` apunta a otra ruta | Exporta `AIRFLOW__CORE__DAGS_FOLDER="$PWD/dags"` |
| `spark-submit: command not found` | Spark no está en el `PATH` | Exporta `SPARK_HOME` y añade `$SPARK_HOME/bin` |
| Airflow usa otra base | `airflow.cfg` tiene rutas de `/home/hdoop` | Usa las variables `AIRFLOW__...` del paso 5 |
| Permisos en `logs/` | UID distinto al dueño de la carpeta | Ajusta permisos o usa otro `AIRFLOW_HOME` |

## 10. Documentación relacionada

- [`dags/README.md`](dags/README.md): estructura del DAG.
- [`hive/README.md`](hive/README.md): DDL y esquema.
- [`spark_jobs/README.md`](spark_jobs/README.md): transformaciones del job.
