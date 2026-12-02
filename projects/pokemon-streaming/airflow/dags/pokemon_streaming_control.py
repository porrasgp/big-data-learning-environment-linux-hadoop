from __future__ import annotations

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.empty import EmptyOperator
from airflow.operators.python import BranchPythonOperator

PROJECT_DIR = "/opt/airflow/project"
SCRIPTS = "/opt/airflow/scripts"

default_args = {
    "owner": "airflow",
    "start_date": datetime(2025, 1, 1),
    "retries": 0,
}

DOC = """
# Pokémon Streaming Lifecycle

Airflow controla el ciclo de vida del stack de `pokemon-streaming`; no ejecuta
el stream infinito como una tarea.

Acciones (`action`):

- `start`: arranca ZooKeeper, Kafka, Spark y el productor; espera salud, verifica
  topics y consume unas alertas de ejemplo.
- `verify`: asume que el stack ya está levantado; espera salud, verifica topics y
  consume alertas.
- `stop`: detiene los contenedores con `podman-compose down`.
- `clean`: detiene y borra volúmenes/checkpoints con `podman-compose down -v`.

Requisito en el host: `systemctl --user enable --now podman.socket` y el socket
montado en el contenedor de Airflow.
"""

ACTIONS = {
    "start": "start_stack",
    "verify": "check_existing",
    "stop": "stop_stack",
    "clean": "clean_stack",
}


def _choose_action(**context) -> str:
    action = str(context["params"].get("action", "start")).lower()
    if action not in ACTIONS:
        raise ValueError(f"action inválida: {action}. Usa: {', '.join(ACTIONS)}")
    return ACTIONS[action]


with DAG(
    dag_id="pokemon_streaming_control",
    description="Ciclo de vida del stack Kafka/Spark de pokemon-streaming",
    start_date=datetime(2025, 1, 1),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    default_args=default_args,
    tags=["pokemon", "streaming", "podman"],
    params={
        "action": "start",
        "n_messages": 3,
    },
    doc_md=DOC,
) as dag:

    start = EmptyOperator(task_id="start")

    check_podman = BashOperator(
        task_id="check_podman",
        bash_command=f"bash {SCRIPTS}/pokemon_control.sh check",
    )

    branch = BranchPythonOperator(
        task_id="choose_action",
        python_callable=_choose_action,
    )

    start_stack = BashOperator(
        task_id="start_stack",
        bash_command=f"bash {SCRIPTS}/pokemon_control.sh start",
    )

    check_existing = EmptyOperator(task_id="check_existing")

    wait_healthy = BashOperator(
        task_id="wait_healthy",
        bash_command=f"bash {SCRIPTS}/pokemon_control.sh wait",
        env={"WAIT_TIMEOUT": "180"},
        append_env=True,
        trigger_rule="none_failed_min_one_success",
    )

    verify_topics = BashOperator(
        task_id="verify_topics",
        bash_command=f"bash {SCRIPTS}/pokemon_control.sh verify",
    )

    sample_alerts = BashOperator(
        task_id="sample_alerts",
        bash_command=f"bash {SCRIPTS}/pokemon_control.sh sample",
        env={
            "N_MESSAGES": "{{ params.n_messages }}",
            "SAMPLE_TIMEOUT_MS": "180000",
        },
        append_env=True,
    )

    stop_stack = BashOperator(
        task_id="stop_stack",
        bash_command=f"bash {SCRIPTS}/pokemon_control.sh stop",
    )

    clean_stack = BashOperator(
        task_id="clean_stack",
        bash_command=f"bash {SCRIPTS}/pokemon_control.sh clean",
    )

    end = EmptyOperator(task_id="end", trigger_rule="all_done")

    start >> check_podman >> branch

    branch >> start_stack >> wait_healthy
    branch >> check_existing >> wait_healthy
    branch >> stop_stack
    branch >> clean_stack

    wait_healthy >> verify_topics >> sample_alerts
    [sample_alerts, stop_stack, clean_stack] >> end
