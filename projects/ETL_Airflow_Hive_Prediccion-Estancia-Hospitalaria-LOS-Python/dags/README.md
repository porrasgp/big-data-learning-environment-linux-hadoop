# `dags/` — DAG de Airflow

Contiene el DAG que orquesta el pipeline. Airflow lo detecta automáticamente si
`dags_folder` apunta a esta carpeta.

| Archivo | DAG | Tareas |
|---|---|---|
| `customer_pipeline.py` | `customer_etl_pipeline` | `start → check_hive → create_hive_table → customer_etl → verify_hive → end` |

## Comportamiento

- `schedule=None` y `catchup=False`: se lanza a mano. Cámbialo a `@daily` si
  quieres programarlo.
- `check_hive` comprueba que Hive responde antes de crear la tabla.
- `create_hive_table` ejecuta `hive/create_tables.sql`.
- `customer_etl` usa `BashOperator` y ejecuta
  `spark-submit <proyecto>/spark_jobs/customer_etl.py`.
- `verify_hive` cuenta filas por departamento en `hospital_db.covid_cleaned`.
- La ruta del job se calcula desde la ubicación del DAG, no está escrita a mano.

## Ejecución manual

```bash
export AIRFLOW__CORE__DAGS_FOLDER="$PWD/../dags"
airflow dags list | grep customer_etl_pipeline
airflow dags trigger customer_etl_pipeline
airflow dags list-runs -d customer_etl_pipeline
```

El DAG importa primero los operadores de `airflow.providers.standard` y, si no
existen, cae a `airflow.operators`. Así funciona tanto en Airflow 2.10 como en
Airflow 3.x.

Para el procedimiento completo consulta
[`../MANUAL_EJECUCION.md`](../MANUAL_EJECUCION.md).
