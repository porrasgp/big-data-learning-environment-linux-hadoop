# Manual de ejecución manual — ETL Airflow + Hive + Spark

Orquesta con Airflow un job de Spark que limpia el dataset hospitalario y lo
guarda en Hive como tabla Parquet.

## 1. Requisitos

- Java 17 y Spark 3.5 con soporte de Hive (`spark-submit`, `spark-sql`).
- Hadoop/HDFS si quieres usar la ruta distribuida; el job tiene un modo local.
- Hive 4 con metastore accesible o un `hive-site.xml` configurado para Spark. En
  esta máquina no hay Hive independiente: el comando `hive` es un envoltorio de
  Spark SQL (`../bigdata-installer/tools/bin/hive`) con metastore Derby local.
- Airflow 2.10+ o 3.x con `LocalExecutor`.
- El CSV de entrada del proyecto hermano:
  `projects/Prediccion-Estancia-Hospitalaria-LOS-Python/Data/hospital_covid_data.csv`.

Todos los comandos parten de la raíz de este proyecto:

```bash
cd projects/ETL_Airflow_Hive_Prediccion-Estancia-Hospitalaria-LOS-Python
```

### 1.1. Java y Hadoop locales

Las herramientas se instalan una sola vez con el repositorio
[`bigdata-installer`](../bigdata-installer/). Ese instalador deja Java,
Hadoop, Spark, Hive y Airflow en `../bigdata-installer/tools` y genera un `env.sh` con todas
las rutas. En cada terminal, cárgalo antes de usar el proyecto:

```bash
# Solo la primera vez, si aún no está instalado:
#   cd ../bigdata-installer && ./install.sh
source ../bigdata-installer/bin/env.sh
```

Así `java`, `hdfs`, `hadoop`, `spark-submit`, `spark-sql`, `hive` y (si se
instaló) `airflow` quedan disponibles, sin exportar rutas a mano.

Comprueba que responden:

```bash
java -version
hdfs version
```

Si `hdfs dfs -ls /` falla porque los demonios están parados, arráncalos y sal
del modo seguro (el NameNode ya está formateado en `../bigdata-installer/tools/hdfs/`):

```bash
hdfs --daemon start namenode
hdfs --daemon start datanode
hdfs dfsadmin -safemode leave
```

Comprueba con `jps` (deben aparecer `NameNode` y `DataNode`) y con
`hdfs dfs -ls /`.

Con el entorno cargado funciona la Opción A del paso 2; si no lo cargas, usa la
Opción B y el job leerá el CSV local.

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

Si el comando `hdfs` no está en el `PATH`, el job lee directamente el CSV del
proyecto hermano (`../Prediccion-Estancia-Hospitalaria-LOS-Python/Data/`). No
necesita HDFS.

Para usar otro archivo, define `HOSPITAL_INPUT` con una ruta local que exista o
con una URI `hdfs:///`:

```bash
export HOSPITAL_INPUT=/ruta/real/a/hospital_covid_data.csv
```

Para volver al comportamiento por defecto, quítala:

```bash
unset HOSPITAL_INPUT
```

El job imprime al empezar la ruta que va a usar:
`[customer_etl] CSV de entrada: ...`. Compruébalo antes de lanzarlo con
`echo "${HOSPITAL_INPUT:-(sin definir)}"`.

> `/ruta/al/...` es solo un ejemplo del manual. Si exportas una ruta que no
> existe, el job termina con `HOSPITAL_INPUT=... no es un archivo local existente`.

## 3. Crear la tabla en Hive

En este entorno no hay Hive independiente: el comando `hive` es un envoltorio
en `../bigdata-installer/tools/bin/hive` que ejecuta Spark SQL, así que se usa igual:

```bash
hive -f hive/create_tables.sql
```

Equivale a ejecutarlo directamente con Spark:

```bash
spark-sql -f hive/create_tables.sql
```

La salida de `hive` y `spark-sql` viene limpia: el instalador escribe
`tools/spark-3.5.5-bin-hadoop3/conf/log4j2.properties`, que sube a `ERROR` los
avisos inofensivos de Hadoop y Hive (`NativeCodeLoader`, `HiveConf`,
`ObjectStore`, `SessionState`). Los errores reales siguen visibles. Ese archivo
afecta a todo Spark de la instalación, incluido el job de Airflow; si necesitas
todos los mensajes, cambia `rootLogger.level` a `INFO`.

Comprueba la tabla:

```bash
hive -e "SHOW TABLES IN hospital_db"
```

El DDL crea `hospital_db.covid_cleaned` con las columnas ya normalizadas y
`STORED AS PARQUET`. El metastore Derby (`metastore_db/`) y el warehouse
(`spark-warehouse/`) se crean en la raíz del proyecto; ejecuta `hive` y
`spark-submit` desde ahí para que compartan el mismo metastore. El job de Spark
vuelve a crear la base si hace falta y sobrescribe la tabla al escribir.

> `beeline -u jdbc:hive2://localhost:10000` solo funciona si hay un HiveServer2
> escuchando en el puerto 10000; en esta máquina no lo hay.

## 4. Ejecutar Spark a mano

Antes de lanzar el job, comprueba que `HOSPITAL_INPUT` no está definida en tu
terminal. Si lo estuvo en una sesión anterior (por ejemplo, copiando el ejemplo
`/ruta/al/...` de este manual), el job falla con:

```text
HOSPITAL_INPUT=/ruta/al/hospital_covid_data.csv no es un archivo local existente.
Usa una ruta real, una URI hdfs:/// o quita la variable con 'unset HOSPITAL_INPUT'.
```

Para evitarlo:

```bash
echo "${HOSPITAL_INPUT:-(sin definir)}"   # debe imprimir (sin definir)
unset HOSPITAL_INPUT                      # si imprimió una ruta
spark-submit --master local[2] spark_jobs/customer_etl.py
```

La primera línea del job debe ser `[customer_etl] CSV de entrada: hdfs:///user/hdoop/hospital/input/hospital_covid_data.csv`
cuando HDFS está activo.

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

El instalador `bigdata-installer` crea un venv con Apache Airflow en
`../bigdata-installer/tools/venv-airflow` y añade su `bin/` al `PATH` al cargar `env.sh`.
Cada proyecto sigue usando su propio `AIRFLOW_HOME`, su base de datos y su
puerto, así que este venv solo aporta el comando `airflow`.

Si prefieres un venv local para este proyecto, también vale:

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
# Con SQLite Airflow 2.10 no admite LocalExecutor: usa SequentialExecutor.
export AIRFLOW__CORE__EXECUTOR=SequentialExecutor
export AIRFLOW__CORE__LOAD_EXAMPLES=False
export AIRFLOW__DATABASE__SQL_ALCHEMY_CONN="sqlite:///$PWD/airflow.db"
export AIRFLOW__LOGGING__BASE_LOG_FOLDER="$PWD/logs"
# El airflow.cfg incluido es de Airflow 3 (simple_auth_manager y xcom de airflow.sdk).
# Con Airflow 2.10.5 hay que usar el gestor FAB y el xcom clásico:
export AIRFLOW__CORE__AUTH_MANAGER=airflow.providers.fab.auth_manager.fab_auth_manager.FabAuthManager
export AIRFLOW__CORE__XCOM_BACKEND=airflow.models.xcom.BaseXCom
```

Inicializa la base:

```bash
airflow db migrate
```

> El `airflow.db` que hay en esta carpeta lo creó otra versión de Airflow
> (revisión `b4f1a7d2c903`). Con Airflow 2.10.5, `airflow db migrate` falla con
> `AttributeError: execution_date`. Es un archivo regenerable: aparta la base y
> sus archivos de SQLite, y después migra una base nueva:
>
> ```bash
> for f in airflow.db airflow.db-shm airflow.db-wal; do [ -e "$f" ] && mv "$f" "$f.antiguo"; done
> airflow db migrate
> ```
>
> Esta secuencia se probó en una base nueva: la migración termina y se pueden
> crear usuarios.

Arranca los servicios. La forma más sencilla es:

```bash
AIRFLOW__WEBSERVER__WEB_SERVER_PORT=8083 airflow standalone
```

También puedes usar dos terminales. En Airflow 2.x el servidor web es
`airflow webserver`; en Airflow 3.x el comando es `airflow api-server`:

```bash
# Terminal 1 (Airflow 2.x)
airflow webserver --port 8083
# Terminal 1 (Airflow 3.x)
airflow api-server --port 8083

# Terminal 2
airflow scheduler
```

Este proyecto usa el puerto **8083** para no chocar con el Airflow en Docker de
`Prediccion-Estancia-Hospitalaria-LOS-Python` (8080).

Abre <http://localhost:8083> con el usuario `admin`. La contraseña la genera
`airflow standalone` la primera vez:

- Aparece en la salida del comando: `Login with username: admin  password: ...`.
- Se guarda en `$AIRFLOW_HOME/standalone_admin_password.txt`, legible solo por
  tu usuario. Si ya no tienes la salida, léela con:

```bash
cat "$AIRFLOW_HOME/standalone_admin_password.txt"
```

El archivo `simple_auth_manager_passwords.json.generated` lo crea el gestor de
Airflow 3. Con Airflow 2.10.5 no se genera; si existe en el proyecto, es de una
ejecución anterior y no sirve para este arranque.

Si prefieres crear tu propio usuario, en lugar de usar `standalone`:

```bash
airflow users create --username admin --firstname Admin --lastname Local \
  --role Admin --email admin@example.org --password 'cambia-esta-clave'
```

Cambia la contraseña fuera de un entorno de práctica.

## 6. Lanzar el DAG

El DAG `customer_etl_pipeline` tiene `schedule=None` y `catchup=False`: se lanza
a mano. Para programarlo, cambia `schedule=None` por `schedule="@daily"`.

Estos comandos se lanzan en una **segunda terminal**, mientras `airflow standalone`
sigue corriendo en la primera (sección 5). En la segunda terminal repite el
entorno y las variables de Airflow, para que lea la misma base de datos y la
misma carpeta de DAGs:

```bash
cd projects/ETL_Airflow_Hive_Prediccion-Estancia-Hospitalaria-LOS-Python
source ../bigdata-installer/tools/env.sh
unset HOSPITAL_INPUT
export AIRFLOW_HOME="$PWD"
export AIRFLOW__CORE__DAGS_FOLDER="$PWD/dags"
export AIRFLOW__CORE__EXECUTOR=SequentialExecutor
export AIRFLOW__CORE__AUTH_MANAGER=airflow.providers.fab.auth_manager.fab_auth_manager.FabAuthManager
export AIRFLOW__CORE__XCOM_BACKEND=airflow.models.xcom.BaseXCom
export AIRFLOW__DATABASE__SQL_ALCHEMY_CONN="sqlite:///$PWD/airflow.db"
```

Después lanza el DAG y revisa su estado:

```bash
airflow dags trigger customer_etl_pipeline
airflow dags list-runs -d customer_etl_pipeline
```

- Si `customer_etl_pipeline` no aparece, espera unos segundos: el scheduler tarda
  en leer la carpeta `dags/`. Comprueba con `airflow dags list | grep customer_etl`.
- Si `trigger` responde `DagNotFound`, el DAG todavía no está en la base: espera
  a que `standalone` lo registre o ejecuta `airflow dags reserialize`.
- `unset HOSPITAL_INPUT` evita que el job reciba la ruta de ejemplo del manual.
- El `state` de `list-runs` pasa de `running` a `success` o `failed`. Para ver el
  log de una tarea, usa la interfaz web en <http://localhost:8083>.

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
| `hdfs: command not found` | El entorno no está cargado | `source ../bigdata-installer/bin/env.sh` |
| `hive: command not found` | Falta `../bigdata-installer/tools/bin` en el `PATH` | Carga `env.sh` o usa `spark-sql -f hive/create_tables.sql` |
| `Name node is in safe mode` | HDFS arrancó en modo seguro | `hdfs dfsadmin -safemode leave` |
| `Unable to instantiate HiveSessionState` | Spark no encuentra el metastore | Configura `hive-site.xml` o arranca Hive antes del job |
| `HOSPITAL_INPUT=... no es un archivo local existente` | `HOSPITAL_INPUT` apunta a una ruta que no existe (p. ej. el ejemplo `/ruta/al/...`) | `unset HOSPITAL_INPUT` o corrige la ruta |
| `No encuentro el CSV de entrada` | sin HDFS ni `HOSPITAL_INPUT`, y falta el CSV del proyecto hermano | revisa `../Prediccion-Estancia-Hospitalaria-LOS-Python/Data/` |
| `Path does not exist` con la ruta HDFS por defecto | CSV no subido a HDFS | Ejecuta el paso 2 (Opción A) |
| El DAG no aparece | `dags_folder` apunta a otra ruta | Exporta `AIRFLOW__CORE__DAGS_FOLDER="$PWD/dags"` |
| `spark-submit: command not found` | Spark no está en el `PATH` | `source ../bigdata-installer/bin/env.sh` |
| El puerto 8083 está ocupado | Otro proceso lo usa | Cambia `--port` en `airflow` |
| Airflow usa otra base | `airflow.cfg` tiene rutas de `/home/hdoop` | Usa las variables `AIRFLOW__...` del paso 5 |
| `AttributeError: execution_date` al migrar | `airflow.db` lo creó otra versión de Airflow | aparta `airflow.db*` y ejecuta `airflow db migrate` (sección 5) |
| `cannot use SQLite with the LocalExecutor` | SQLite no admite LocalExecutor en Airflow 2.10 | `export AIRFLOW__CORE__EXECUTOR=SequentialExecutor` (sección 5) |
| `Table 'xcom' is already defined` o `No module named 'airflow.sdk'` | el `airflow.cfg` usa el xcom de Airflow 3 | `export AIRFLOW__CORE__XCOM_BACKEND=airflow.models.xcom.BaseXCom` (sección 5) |
| `No module named 'airflow.api_fastapi'` | el `airflow.cfg` usa el gestor de Airflow 3 | exporta `AIRFLOW__CORE__AUTH_MANAGER` como en el paso 5 |
| No encuentro la contraseña de `admin` | `standalone` la generó en otra ejecución | `cat "$AIRFLOW_HOME/standalone_admin_password.txt"` o crea un usuario con `airflow users create` |
| Permisos en `logs/` | UID distinto al dueño de la carpeta | Ajusta permisos o usa otro `AIRFLOW_HOME` |

## 10. Documentación relacionada

- [`dags/README.md`](dags/README.md): estructura del DAG.
- [`hive/README.md`](hive/README.md): DDL y esquema.
- [`spark_jobs/README.md`](spark_jobs/README.md): transformaciones del job.
