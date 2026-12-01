# `airflow/dags/` — DAG del pipeline hospitalario

Contiene el DAG que encadena la conversión del Excel y el entrenamiento del
modelo.

| Archivo | DAG | Tareas |
|---|---|---|
| `hospital_pipeline.py` | `hospital_ml_pipeline` | `upload_excel_hdfs → train_model` |

## Comportamiento

- `schedule_interval=None`: solo se ejecuta cuando se lanza a mano.
- `upload_excel_hdfs` ejecuta
  `python /opt/airflow/projects/xlsx_to_hdfs_pipeline.py`.
- `train_model` ejecuta
  `spark-submit /opt/airflow/projects/App.py`.
- `start_date` es `2025-01-01` y `catchup=False`.

Las rutas `/opt/airflow/projects/...` existen porque el compose monta la raíz del
proyecto en ese directorio.

## Ejecución manual

Desde la interfaz de Airflow, activa el DAG y pulsa **Trigger DAG**.

Por CLI, dentro del contenedor del scheduler:

```bash
docker exec -it airflow_scheduler airflow dags trigger hospital_ml_pipeline
docker exec -it airflow_scheduler airflow dags list-runs -d hospital_ml_pipeline
```

Comprobar que el DAG se carga:

```bash
docker exec -it airflow_scheduler airflow dags list | grep hospital_ml_pipeline
```

Si no aparece, revisa que `airflow/dags` esté montado y que el scheduler haya
terminado de escanear la carpeta.

Ver [`../../MANUAL_EJECUCION.md`](../../MANUAL_EJECUCION.md) para el flujo
completo.
