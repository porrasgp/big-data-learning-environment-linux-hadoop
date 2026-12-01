# `hive/` — DDL de Hive

Define la base de datos y la tabla donde Spark guarda el dataset limpio.

| Archivo | Contenido |
|---|---|
| `create_tables.sql` | Crea `hospital_db` y la tabla Parquet `covid_cleaned` |

## Esquema

La tabla tiene 15 columnas ya normalizadas:

- Identificación: `patient_id`.
- Datos del hospital: `available_extra_rooms_in_hospital`, `department`,
  `ward_facility_code`, `doctor_name`, `staff_available`.
- Datos del paciente: `age`, `gender`, `type_of_admission`,
  `severity_of_illness`, `health_conditions`, `visitors_with_patient`,
  `insurance`, `admission_deposit`.
- Variable objetivo: `stay_in_days`.

Tipos: `STRING` para categóricas, `INT` para conteos y edad, `DOUBLE` para
depósito y estancia.

## Ejecución manual

```bash
hive -f hive/create_tables.sql
```

O con Beeline:

```bash
beeline -u jdbc:hive2://localhost:10000 -f hive/create_tables.sql
```

Comprobar la tabla:

```bash
hive -e "DESCRIBE FORMATTED hospital_db.covid_cleaned"
```

El job de Spark crea la base si no existe y escribe la tabla en modo
`overwrite`; este DDL sirve para documentar el esquema y preparar Hive antes de
la primera carga. Ver [`../spark_jobs/README.md`](../spark_jobs/README.md).
