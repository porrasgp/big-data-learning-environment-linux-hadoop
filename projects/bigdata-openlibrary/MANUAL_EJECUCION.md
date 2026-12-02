# Manual de ejecución manual — bigdata-openlibrary

Pipeline Medallion (bronze → silver → gold) sobre un subconjunto de los dumps
de Open Library. El núcleo trabaja con CSV locales; la extensión publica el gold
en HDFS y lo carga en PostgreSQL.

## 1. Requisitos

- Linux con `bash`, `python3` y conexión a internet para la primera instalación.
- Java 17, Hadoop 3.5, un venv con `pyspark`/`psycopg` y binarios de PostgreSQL.
  No hace falta instalarlos a mano: `entorno.sh` los detecta o los prepara.
- `reportlab` solo si vas a regenerar `manual/manual.pdf` (está en
  `requirements.txt`).

Todo se ejecuta desde la raíz del proyecto:

```bash
cd projects/bigdata-openlibrary
```

### 1.1. Java y Hadoop locales

Las herramientas se instalan una sola vez con el repositorio
[`bigdata-installer`](../bigdata-installer/), que deja Java, Hadoop,
Spark, Hive y Airflow en `../bigdata-installer/tools` y genera un `env.sh` con las rutas. En
cada terminal, cárgalo antes de usar el proyecto:

```bash
# Solo la primera vez, si aún no está instalado:
#   cd ../bigdata-installer && ./install.sh
source ../bigdata-installer/bin/env.sh
```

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

`entorno.sh` sigue funcionando por sí solo (detecta y configura Java, Hadoop,
venv y PostgreSQL), pero si ya cargaste `env.sh` no hace falta que vuelva a
instalar nada.

## 2. Camino rápido

```bash
# Núcleo: convierte dump/raw/*.tsv.gz a data/*.csv y ejecuta bronze, silver y gold.
bash ejecutar_todo.sh

# Flujo completo: lo anterior + HDFS + PostgreSQL + consultas de ejemplo.
bash ejecutar_todo_completo.sh
```

`ejecutar_todo.sh` convierte los dumps automáticamente si faltan los CSV de
`data/`. No descarga nada: los dumps pequeños ya están en `dump/raw/`.

## 3. Ejecución paso a paso

### 3.1. Convertir los dumps

```bash
python3 dump/convertir_a_csv.py
```

Salida esperada en `data/`: `authors.csv`, `works.csv`, `editions.csv`,
`ratings.csv` y `reading-log.csv`. El conversor usa solo la biblioteca estándar.

### 3.2. Preparar el entorno

```bash
source entorno.sh
ol_detectar_java
ol_detectar_hadoop
ol_detectar_venv "pyspark"
ol_resumen_entorno
```

Comprueba que el resumen muestra las rutas de Java, Hadoop y el venv. No uses
el `python3` del sistema para los scripts de Spark: usa el que deja `entorno.sh`
en `$VENV`.

### 3.3. Ejecutar el Medallion

```bash
python3 etl/01_bronze.py
python3 etl/02_silver.py
python3 etl/03_gold.py
```

El orden importa: cada fase lee la salida de la anterior.

| Fase | Lee | Escribe |
|---|---|---|
| Bronze | `data/*.csv` | `data/bronze/*.csv` + `_MANIFEST.csv` |
| Silver | `data/bronze/` | `data/silver/*.csv` + `_rechazados/` |
| Gold | `data/silver/` | `data/gold/dim_*.csv`, `fact_*.csv`, `resumen_*.csv` |

### 3.4. Publicar en HDFS

```bash
source entorno.sh
ol_detectar_hadoop
bash hdfs/cargar_gold.sh
bash hdfs/reportar_hdfs.sh
```

La ruta por defecto es `/medallion/gold/fecha=AAAA-MM-DD`. Para fijar la fecha:

```bash
OL_FECHA=2026-11-25 bash hdfs/cargar_gold.sh
```

### 3.5. Cargar en PostgreSQL

```bash
source entorno.sh
ol_detectar_venv "psycopg"
ol_detectar_pg
ol_asegurar_postgres
ol_asegurar_roles_pg

"$VENV/bin/python3" postgres/cargar_gold.py --reiniciar
"$PGBIN/psql" -v ON_ERROR_STOP=1 -d "$PGDATABASE" -f sql/verificar.sql
"$PGBIN/psql" -v ON_ERROR_STOP=1 -d "$PGDATABASE" -f sql/consultas.sql
```

`--reiniciar` borra y recrea el esquema `estrella`. Sin esa opción el cargador
avisa si las tablas ya existen para no borrar datos por accidente.

### 3.6. Regenerar el manual PDF

```bash
source entorno.sh
ol_detectar_venv "pyspark"
bash manual/generar_pdf.sh
```

Se genera `manual/manual.pdf` a partir de `manual/manual.md`.

## 4. Resultados esperados

| Tabla o archivo | Filas |
|---|---:|
| `data/authors.csv` | 381 |
| `data/works.csv` | 200 |
| `data/editions.csv` | 1.507 |
| `data/ratings.csv` | 47.443 |
| `data/reading-log.csv` | 1.160.547 |
| `data/silver/editions.csv` | 1.504 (3 rechazadas por título vacío) |
| `data/gold/dim_obra.csv` | 200 |
| `data/gold/dim_fecha.csv` | 3.287 |
| `data/gold/fact_valoracion.csv` | 47.443 |
| `data/gold/fact_lectura.csv` | 1.160.547 |
| `data/gold/resumen_valoraciones_anio.csv` | 9 |

En PostgreSQL, `sql/verificar.sql` debe devolver 0 filas huérfanas y una suma de
control de 47.443 valoraciones con promedio 4,13.

## 5. Repetir desde cero

```bash
rm -rf data/bronze data/silver data/gold data/*.csv
bash ejecutar_todo.sh
```

Para borrar también la publicación en HDFS y el esquema de PostgreSQL:

```bash
source entorno.sh
ol_detectar_hadoop
hdfs dfs -rm -r -f /medallion/gold/fecha=AAAA-MM-DD
ol_detectar_pg
"$PGBIN/psql" -v ON_ERROR_STOP=1 -d "$PGDATABASE" -c 'DROP SCHEMA IF EXISTS estrella CASCADE;'
```

## 6. Problemas frecuentes

| Síntoma | Causa probable | Solución |
|---|---|---|
| `hdfs: command not found` | El entorno no está cargado | `source ../bigdata-installer/bin/env.sh` |
| `Name node is in safe mode` | HDFS arrancó en modo seguro | `hdfs dfsadmin -safemode leave` |
| `Faltan los CSV en data/ y no hay dumps` | No existe `dump/raw/*.tsv.gz` | Revisa `dump/README.md` y restaura los dumps |
| `ModuleNotFoundError: pyspark` | Se usó el Python del sistema | Ejecuta `source entorno.sh && ol_detectar_venv "pyspark"` |
| HDFS no responde | NameNode/DataNode parados | `hdfs/cargar_gold.sh` intenta arrancarlos; revisa los logs |
| `psql: rol no existe` | Falta el rol de `PGUSER` | Ejecuta `ol_asegurar_roles_pg` |
| El PDF no se genera | Falta `reportlab` | `"$VENV/bin/python3" -m pip install -r requirements.txt` |

## 7. Ejecutar con Airflow

La carpeta `airflow/` contiene una instancia propia de Airflow 2.10.5 con Java
17, Hadoop 3.5, Spark 3.5.3 y el venv del proyecto. El DAG
`openlibrary_medallion` orquesta las mismas fases que `ejecutar_todo_completo.sh`
sin modificar los scripts:

```bash
cd airflow
AIRFLOW_UID=$(id -u) docker compose up --build -d
```

Interfaz: <http://localhost:8081> · usuario `admin` / contraseña `admin`.

Tareas del DAG: `preflight → convert_dumps → bronze → silver → gold →
publish_hdfs` y `load_postgres → verify_postgres`. Con `skip_hdfs=true` o
`skip_postgres=true` puedes omitir una rama. `OL_FECHA` se pasa como parámetro
`fecha`; vacío usa la fecha actual.

```bash
docker compose exec airflow-scheduler airflow dags list
docker compose exec airflow-scheduler airflow dags trigger openlibrary_medallion
docker compose logs -f airflow-scheduler
```

Detener:

```bash
docker compose down
docker compose down -v   # borra también la base de Airflow
```

El detalle está en [`airflow/README.md`](airflow/README.md).

## 8. Documentación relacionada

- [`README.md`](README.md): visión general y estructura.
- [`docs/flujo.md`](docs/flujo.md): diagramas del flujo de datos.
- [`docs/medallion.md`](docs/medallion.md): qué hace cada capa.
- [`manual/manual.pdf`](manual/manual.pdf): guía extensa con pgAdmin y teoría.
- [`proyecto_final/README.md`](proyecto_final/README.md): casos de estudio y rúbrica.
