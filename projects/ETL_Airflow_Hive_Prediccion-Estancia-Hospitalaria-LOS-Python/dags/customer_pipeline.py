from __future__ import annotations

import os
from datetime import datetime, timedelta

from airflow import DAG

try:
    from airflow.providers.standard.operators.bash import BashOperator
    from airflow.providers.standard.operators.empty import EmptyOperator
except ImportError:
    from airflow.operators.bash import BashOperator
    from airflow.operators.empty import EmptyOperator

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(PROJECT_DIR, "scripts")

default_args = {
    "owner": "airflow",
    "start_date": datetime(2025, 1, 1),
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

DOC = """
# Customer ETL (Hospital + Hive)

1. `check_hive`: comprueba que Hive/Beeline responde.
2. `create_hive_table`: ejecuta `hive/create_tables.sql`.
3. `customer_etl`: lanza `spark_jobs/customer_etl.py`.
4. `verify_hive`: cuenta filas por departamento en `hospital_db.covid_cleaned`.

El DAG es manual (`schedule=None`). Cámbialo a `@daily` si quieres programarlo.
"""

with DAG(
    dag_id="customer_etl_pipeline",
    description="Limpieza Spark y tabla Parquet en Hive para el dataset hospitalario",
    start_date=datetime(2025, 1, 1),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    default_args=default_args,
    tags=["hospital", "hive", "spark"],
    doc_md=DOC,
) as dag:

    start = EmptyOperator(task_id="start")

    check_hive = BashOperator(
        task_id="check_hive",
        bash_command=f"bash {SCRIPTS}/check_hive.sh ",
        env={"PROJECT_DIR": PROJECT_DIR},
        append_env=True,
    )

    create_hive_table = BashOperator(
        task_id="create_hive_table",
        bash_command=f"bash {SCRIPTS}/create_hive_table.sh ",
        env={"PROJECT_DIR": PROJECT_DIR},
        append_env=True,
    )

    customer_etl = BashOperator(
        task_id="customer_etl",
        bash_command=f"bash {SCRIPTS}/run_customer_etl.sh ",
        env={"PROJECT_DIR": PROJECT_DIR},
        append_env=True,
    )

    verify_hive = BashOperator(
        task_id="verify_hive",
        bash_command=f"bash {SCRIPTS}/verify_hive.sh ",
        env={"PROJECT_DIR": PROJECT_DIR},
        append_env=True,
    )

    end = EmptyOperator(task_id="end")

    start >> check_hive >> create_hive_table >> customer_etl >> verify_hive >> end
