# `scripts/` — wrappers del DAG de Hive

| Script | Función |
|---|---|
| `check_hive.sh` | Comprueba que `hive` o `beeline` responden |
| `create_hive_table.sh` | Ejecuta `hive/create_tables.sql` |
| `run_customer_etl.sh` | Lanza `spark_jobs/customer_etl.py` con `spark-submit` |
| `verify_hive.sh` | Cuenta filas por departamento en `hospital_db.covid_cleaned` |

El DAG `customer_etl_pipeline` los llama en orden. Todos requieren que `hive`,
`beeline`, `spark-submit` y `spark-sql` estén en el `PATH` del usuario que
ejecuta Airflow. Si falta Hive, `check_hive.sh` falla con un mensaje claro.
