# Proyectos del repositorio

Cada proyecto es independiente y tiene su propio manual de ejecución manual.
Empieza por el manual del proyecto que quieras ejecutar; dentro de cada carpeta
encontrarás un `README.md` que explica qué hace esa parte.

## Requisitos del entorno

Las herramientas (Java, Hadoop/HDFS, Spark, Hive, PostgreSQL y Airflow) se
instalan **una sola vez** con el repositorio hermano
[`bigdata-installer`](bigdata-installer/):

```bash
cd projects/bigdata-installer
./install.sh            # stack completo
./install.sh --minimal  # solo Java + Hadoop/HDFS + Spark
./install.sh --doctor   # comprobar el estado
```

Después, en cada terminal donde vayas a ejecutar un proyecto:

```bash
source projects/bigdata-installer/bin/env.sh
```

Manual del instalador: [`bigdata-installer/MANUAL_EJECUCION.md`](bigdata-installer/MANUAL_EJECUCION.md) (PDF incluido).

Hadoop/HDFS se comparten entre proyectos, pero cada proyecto aísla su venv, su
metastore de Spark y su `AIRFLOW_HOME`/base de datos/puerto.

| Proyecto | Tema | Airflow | Manual |
|---|---|---|---|
| [`bigdata-openlibrary`](bigdata-openlibrary/) | ETL Medallion, HDFS, PostgreSQL y Open Library | `airflow/` · puerto 8081 | [`MANUAL_EJECUCION.md`](bigdata-openlibrary/MANUAL_EJECUCION.md) |
| [`pokemon-streaming`](pokemon-streaming/) | Kafka, ZooKeeper y Spark Structured Streaming | `airflow/` · puerto 8082 | [`MANUAL_EJECUCION.md`](pokemon-streaming/MANUAL_EJECUCION.md) |
| [`Prediccion-Estancia-Hospitalaria-LOS-Python`](Prediccion-Estancia-Hospitalaria-LOS-Python/) | Machine Learning con Spark MLlib sobre HDFS | `airflow/` · puerto 8080 | [`MANUAL_EJECUCION.md`](Prediccion-Estancia-Hospitalaria-LOS-Python/MANUAL_EJECUCION.md) |
| [`ETL_Airflow_Hive_Prediccion-Estancia-Hospitalaria-LOS-Python`](ETL_Airflow_Hive_Prediccion-Estancia-Hospitalaria-LOS-Python/) | Airflow, Hive y Spark para el dataset hospitalario | Airflow local · puerto 8083 | [`MANUAL_EJECUCION.md`](ETL_Airflow_Hive_Prediccion-Estancia-Hospitalaria-LOS-Python/MANUAL_EJECUCION.md) |
| [Laboratorio 2](../Laboratorio%202/) | Ejercicio guiado de SQL con SQLite | [`MANUAL_EJECUCION.md`](../Laboratorio%202/MANUAL_EJECUCION.md) |

## Orden recomendado

1. `bigdata-openlibrary`: no necesita clúster; es el más sencillo para empezar.
2. `pokemon-streaming`: solo necesita Docker o Podman con Compose.
3. `Prediccion-Estancia-Hospitalaria-LOS-Python`: Spark local; HDFS es opcional.
4. `ETL_Airflow_Hive_Prediccion-Estancia-Hospitalaria-LOS-Python`: requiere Airflow, Hive y Spark.
5. `Laboratorio 2`: ejercicio de SQL; no necesita Spark ni Hadoop.

## Airflow por proyecto

Cada proyecto tiene su propia instancia de Airflow y su propio DAG; no comparten
scheduler, base de metadatos ni puerto. Arranca solo la que necesites:

```bash
# bigdata-openlibrary
cd projects/bigdata-openlibrary/airflow && docker compose up --build -d

# pokemon-streaming (requiere podman.socket en el host)
cd projects/pokemon-streaming/airflow && docker compose up --build -d

# Prediccion-Estancia-Hospitalaria-LOS-Python
cd projects/Prediccion-Estancia-Hospitalaria-LOS-Python/airflow && docker compose up --build -d
```

`ETL_Airflow_Hive_...` conserva su Airflow local (puerto **8083**) y su DAG en
`dags/`. El puerto 8083 evita el choque con `Prediccion...` (8080) y con Spark
Master (8080) de `pokemon-streaming`.

## Convenciones

- Los comandos se ejecutan desde la raíz del repositorio salvo que el manual
  indique otro directorio.
- Los datos generados (`data/`, `output/`, `logs/`, `airflow.db`) se pueden
  regenerar y no forman parte de la entrega.
- Si un comando necesita `sudo`, el manual lo indica explícitamente.
