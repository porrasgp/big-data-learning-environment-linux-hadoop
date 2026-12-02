# `spark_jobs/` — job de limpieza y carga

Contiene el job de PySpark que transforma el CSV hospitalario y lo guarda como
tabla Parquet en Hive.

| Archivo | Función |
|---|---|
| `customer_etl.py` | Lee el CSV, limpia y escribe `hospital_db.covid_cleaned` |

## Entrada

Por orden de prioridad:

1. `HOSPITAL_INPUT`, si está definida. Puede ser una ruta local que exista o una
   URI `hdfs:///` o `file://`. Si la ruta no existe, el job termina con un
   mensaje claro antes de arrancar Spark.
2. `hdfs:///user/hdoop/hospital/input/hospital_covid_data.csv` si existe el
   comando `hdfs`.
3. `../Prediccion-Estancia-Hospitalaria-LOS-Python/Data/hospital_covid_data.csv`
   en modo local.

El job imprime la ruta que usa: `[customer_etl] CSV de entrada: ...`. Las rutas
locales se convierten a `file://`, porque con `HADOOP_CONF_DIR` definido Spark
resolvería una ruta sin esquema contra HDFS.

## Transformaciones

- Renombra las columnas originales a `snake_case`.
- Extrae los años de `age` con una expresión regular y lo convierte a `INT`.
- Convierte a `INT` las habitaciones, el personal y las visitas.
- Convierte a `DOUBLE` el depósito y `Stay (in days)`.
- Elimina duplicados.
- Elimina filas sin `patient_id` o `stay_in_days`.
- Rellena categóricas con `Unknown` y numéricas con `0`.
- Pasa `department` a mayúsculas.

## Salida

`hospital_db.covid_cleaned`, tabla gestionada en formato Parquet. El modo de
escritura es `overwrite`.

## Ejecución manual

```bash
spark-submit --master local[2] spark_jobs/customer_etl.py
```

Comprobar:

```bash
spark-sql -e "SELECT count(*) FROM hospital_db.covid_cleaned"
```

Requiere un metastore de Hive accesible (`enableHiveSupport()`). Si falla,
revisa [`../hive/README.md`](../hive/README.md) y el manual del proyecto.
