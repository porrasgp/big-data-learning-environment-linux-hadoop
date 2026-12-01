# ETL con Airflow, Hive y Spark — estancia hospitalaria

Proyecto de orquestación para el dataset hospitalario. Airflow lanza un job de
Spark que limpia el CSV, lo escribe como tabla Parquet en Hive y deja los datos
listos para análisis.

## Flujo

```text
hospital_covid_data.csv
        |
        |  Airflow: customer_etl_pipeline
        v
spark_jobs/customer_etl.py
        |
        |  limpieza + tipado + deduplicación
        v
hive: hospital_db.covid_cleaned (Parquet)
```

## Estructura

| Carpeta | Contenido |
|---|---|
| [`dags/`](dags/) | DAG `customer_etl_pipeline` que ejecuta `spark-submit` |
| [`hive/`](hive/) | DDL de la base y la tabla `covid_cleaned` |
| [`spark_jobs/`](spark_jobs/) | Job de Spark que transforma y guarda los datos |

`airflow.cfg`, `airflow.db`, `logs/` y
`simple_auth_manager_passwords.json.generated` son archivos generados por
Airflow; no contienen lógica del proyecto.

## Inicio rápido

1. Asegura el CSV de entrada en
   `../Prediccion-Estancia-Hospitalaria-LOS-Python/Data/hospital_covid_data.csv`.
2. Crea la tabla de Hive con `hive -f hive/create_tables.sql`.
3. Arranca Airflow y activa el DAG `customer_etl_pipeline`.

El paso a paso completo, con los comandos de Airflow, Spark y Hive, está en
[`MANUAL_EJECUCION.md`](MANUAL_EJECUCION.md).
