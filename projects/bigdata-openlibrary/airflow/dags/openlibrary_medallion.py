from __future__ import annotations

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.empty import EmptyOperator
from airflow.operators.python import ShortCircuitOperator

PROJECT_DIR = "/opt/airflow/project"
SCRIPTS = "/opt/airflow/scripts"

default_args = {
    "owner": "airflow",
    "start_date": datetime(2025, 1, 1),
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

DOC = """
# Open Library Medallion

Orquesta el pipeline Medallion de `bigdata-openlibrary` sin modificar su lógica:

1. `preflight`: detecta Java, Hadoop, PySpark y PostgreSQL.
2. `convert`: convierte los dumps si faltan los CSV.
3. `bronze` -> `silver` -> `gold`.
4. `publish_hdfs`: publica el gold en HDFS (opcional).
5. `load_postgres`: carga el esquema estrella en PostgreSQL (opcional).
6. `verify_postgres`: ejecuta `sql/verificar.sql` y las consultas de ejemplo.

Para saltar una rama, lanza el DAG con `skip_hdfs=true` o `skip_postgres=true`.
"""


def _hdfs_enabled(**context) -> bool:
    return not bool(context["params"].get("skip_hdfs", False))


def _postgres_enabled(**context) -> bool:
    return not bool(context["params"].get("skip_postgres", False))


with DAG(
    dag_id="openlibrary_medallion",
    description="Medallion bronze/silver/gold + HDFS + PostgreSQL de bigdata-openlibrary",
    start_date=datetime(2025, 1, 1),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    default_args=default_args,
    tags=["openlibrary", "medallion", "spark"],
    params={
        "fecha": "",
        "skip_hdfs": False,
        "skip_postgres": False,
        "reiniciar": True,
    },
    doc_md=DOC,
) as dag:

    start = EmptyOperator(task_id="start")

    preflight = BashOperator(
        task_id="preflight",
        bash_command=f"bash {SCRIPTS}/preflight.sh ",
    )

    convert = BashOperator(
        task_id="convert_dumps",
        bash_command=f"bash {SCRIPTS}/run_etl.sh convert",
    )

    bronze = BashOperator(
        task_id="bronze",
        bash_command=f"bash {SCRIPTS}/run_etl.sh bronze",
    )

    silver = BashOperator(
        task_id="silver",
        bash_command=f"bash {SCRIPTS}/run_etl.sh silver",
    )

    gold = BashOperator(
        task_id="gold",
        bash_command=f"bash {SCRIPTS}/run_etl.sh gold",
    )

    hdfs_gate = ShortCircuitOperator(
        task_id="hdfs_gate",
        python_callable=_hdfs_enabled,
    )

    postgres_gate = ShortCircuitOperator(
        task_id="postgres_gate",
        python_callable=_postgres_enabled,
    )

    publish_hdfs = BashOperator(
        task_id="publish_hdfs",
        bash_command=f"bash {SCRIPTS}/run_hdfs.sh ",
        env={"OL_FECHA": "{{ params.fecha }}"},
        append_env=True,
    )

    load_postgres = BashOperator(
        task_id="load_postgres",
        bash_command=f"bash {SCRIPTS}/run_postgres.sh ",
        env={"REINICIAR": "{{ params.reiniciar }}"},
        append_env=True,
    )

    verify_postgres = BashOperator(
        task_id="verify_postgres",
        bash_command=f"bash {SCRIPTS}/verify_postgres.sh ",
    )

    end = EmptyOperator(task_id="end", trigger_rule="all_done")

    start >> preflight >> convert >> bronze >> silver >> gold

    gold >> hdfs_gate >> publish_hdfs
    gold >> postgres_gate >> load_postgres >> verify_postgres

    [publish_hdfs, verify_postgres] >> end
