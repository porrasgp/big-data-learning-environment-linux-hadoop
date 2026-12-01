# Proyectos del repositorio

Cada proyecto es independiente y tiene su propio manual de ejecución manual.
Empieza por el manual del proyecto que quieras ejecutar; dentro de cada carpeta
encontrarás un `README.md` que explica qué hace esa parte.

| Proyecto | Tema | Manual |
|---|---|---|
| [`bigdata-openlibrary`](bigdata-openlibrary/) | ETL Medallion, HDFS, PostgreSQL y Open Library | [`MANUAL_EJECUCION.md`](bigdata-openlibrary/MANUAL_EJECUCION.md) |
| [`pokemon-streaming`](pokemon-streaming/) | Kafka, ZooKeeper y Spark Structured Streaming | [`MANUAL_EJECUCION.md`](pokemon-streaming/MANUAL_EJECUCION.md) |
| [`Prediccion-Estancia-Hospitalaria-LOS-Python`](Prediccion-Estancia-Hospitalaria-LOS-Python/) | Machine Learning con Spark MLlib sobre HDFS | [`MANUAL_EJECUCION.md`](Prediccion-Estancia-Hospitalaria-LOS-Python/MANUAL_EJECUCION.md) |
| [`ETL_Airflow_Hive_Prediccion-Estancia-Hospitalaria-LOS-Python`](ETL_Airflow_Hive_Prediccion-Estancia-Hospitalaria-LOS-Python/) | Airflow, Hive y Spark para el dataset hospitalario | [`MANUAL_EJECUCION.md`](ETL_Airflow_Hive_Prediccion-Estancia-Hospitalaria-LOS-Python/MANUAL_EJECUCION.md) |
| [Laboratorio 2](../Laboratorio%202/) | Ejercicio guiado de SQL con SQLite | [`MANUAL_EJECUCION.md`](../Laboratorio%202/MANUAL_EJECUCION.md) |

## Orden recomendado

1. `bigdata-openlibrary`: no necesita clúster; es el más sencillo para empezar.
2. `pokemon-streaming`: solo necesita Docker o Podman con Compose.
3. `Prediccion-Estancia-Hospitalaria-LOS-Python`: Spark local; HDFS es opcional.
4. `ETL_Airflow_Hive_Prediccion-Estancia-Hospitalaria-LOS-Python`: requiere Airflow, Hive y Spark.
5. `Laboratorio 2`: ejercicio de SQL; no necesita Spark ni Hadoop.

## Convenciones

- Los comandos se ejecutan desde la raíz del repositorio salvo que el manual
  indique otro directorio.
- Los datos generados (`data/`, `output/`, `logs/`, `airflow.db`) se pueden
  regenerar y no forman parte de la entrega.
- Si un comando necesita `sudo`, el manual lo indica explícitamente.
