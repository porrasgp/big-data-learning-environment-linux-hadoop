from __future__ import annotations

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.empty import EmptyOperator

PROJECT_DIR = "/opt/airflow/projects"
SCRIPTS = "/opt/airflow/scripts"

default_args = {
    "owner": "airflow",
    "start_date": datetime(2025, 1, 1),
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

DOC = """
# Hospital ML Pipeline

1. `upload_excel_hdfs`: convierte el Excel a CSV y lo sube a HDFS si está disponible.
2. `train_model`: entrena el Random Forest con `spark-submit App.py`.
3. `verify_output`: comprueba `output/predictions` y `output/model`.
"""

with DAG(
    dag_id="hospital_ml_pipeline",
    description="Conversión Excel/CSV + entrenamiento Spark MLlib de estancia hospitalaria",
    start_date=datetime(2025, 1, 1),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    default_args=default_args,
    tags=["hospital", "ml", "spark"],
    doc_md=DOC,
) as dag:

    start = EmptyOperator(task_id="start")

    upload_hdfs = BashOperator(
        task_id="upload_excel_hdfs",
        bash_command=f"bash {SCRIPTS}/upload_excel.sh ",
        env={"PROJECT_DIR": PROJECT_DIR},
        append_env=True,
    )

    train_model = BashOperator(
        task_id="train_model",
        bash_command=f"bash {SCRIPTS}/train_model.sh ",
        env={"PROJECT_DIR": PROJECT_DIR},
        append_env=True,
    )

    verify_output = BashOperator(
        task_id="verify_output",
        bash_command=f"bash {SCRIPTS}/verify_output.sh ",
        env={"PROJECT_DIR": PROJECT_DIR},
        append_env=True,
    )

    start >> upload_hdfs >> train_model >> verify_output
