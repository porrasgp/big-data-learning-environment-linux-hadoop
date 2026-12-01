import os
from datetime import datetime

from airflow import DAG

try:
    from airflow.providers.standard.operators.bash import BashOperator
    from airflow.providers.standard.operators.empty import EmptyOperator
except ImportError:
    from airflow.operators.bash import BashOperator
    from airflow.operators.empty import EmptyOperator

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPARK_JOB = os.path.join(PROJECT_DIR, "spark_jobs", "customer_etl.py")

with DAG(
    dag_id="customer_etl_pipeline",
    start_date=datetime(2025, 1, 1),
    schedule="@daily",
    catchup=False
) as dag:

    start = EmptyOperator(
        task_id="start"
    )

    run_spark_job = BashOperator(
        task_id="customer_etl",
        bash_command=f"spark-submit {SPARK_JOB}"
    )

    end = EmptyOperator(
        task_id="end"
    )

    start >> run_spark_job >> end
