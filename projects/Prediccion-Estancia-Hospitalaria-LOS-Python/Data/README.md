# `Data/` — dataset hospitalario

Datos de entrada del proyecto. El Excel es la fuente original y el CSV es la
versión que leen Spark y Airflow.

| Archivo | Filas | Tamaño | Uso |
|---|---:|---:|---|
| `hospital_covid_data.xlsx` | 500.000 | 33 MB | Fuente original |
| `hospital_covid_data.csv` | 500.000 | 43 MB | Entrada de Spark y Airflow |

## Columnas

| Columna | Tipo | Descripción |
|---|---|---|
| `Available Extra Rooms in Hospital` | entero | Habitaciones libres |
| `Department` | texto | Departamento hospitalario |
| `Ward_Facility_Code` | texto | Código de planta/instalación |
| `doctor_name` | texto | Médico asignado |
| `staff_available` | entero | Personal disponible |
| `patientid` | texto | Identificador del paciente |
| `Age` | texto/entero | Grupo de edad |
| `gender` | texto | Género |
| `Type of Admission` | texto | Tipo de ingreso |
| `Severity of Illness` | texto | Gravedad |
| `health_conditions` | texto | Condiciones previas |
| `Visitors with Patient` | entero | Visitantes |
| `Insurance` | texto | Seguro |
| `Admission_Deposit` | decimal | Depósito de ingreso |
| `Stay (in days)` | decimal | Variable objetivo: días de estancia |

## Uso

- `xlsx_to_hdfs_pipeline.py` convierte el `.xlsx` en `.csv` y, si hay HDFS, lo
  sube a `/user/hdoop/hospital/input`.
- `App.py` lee el CSV desde HDFS o desde esta misma carpeta.
- `ETL_Airflow_Hive_.../spark_jobs/customer_etl.py` usa el CSV como entrada del
  proyecto de Hive.

No edites el CSV a mano: se regenera desde el Excel al ejecutar el pipeline.
