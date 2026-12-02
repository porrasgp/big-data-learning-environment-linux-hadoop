# Instalación detallada del stack

Este documento explica qué hace `install.sh`, cómo cambiar versiones y cómo
resolver los problemas más habituales.

## 1. Requisitos del sistema

- Linux con `bash`, `curl`, `tar` y `python3` (3.9+ con el módulo `venv`).
- Conexión a internet para la primera instalación.
- Espacio en disco: ~2 GB si instalas Hive, Spark y Airflow.
- No hace falta `sudo`: todo va a `tools`.

## 2. Instalación

```bash
cd projects/bigdata-installer
./install.sh
```

El instalador ejecuta estos módulos en orden:

1. `java.sh`: detecta o instala Java 17.
2. `hadoop.sh`: detecta o instala Hadoop 3.5 y escribe su configuración.
3. `hdfs.sh`: formatea el NameNode (si hace falta), arranca HDFS y sale del
   modo seguro.
4. `spark.sh`: detecta o instala Spark 3.5.
5. `python.sh`: comprueba Python y `venv`.
6. `hive.sh`: detecta o instala Hive 4.0.1 con Java 11 (opcional).
7. `postgres.sh`: instala binarios de PostgreSQL con `pgserver` y arranca el
   servicio (opcional).
8. `airflow.sh`: crea un venv con Apache Airflow (opcional).

Al terminar escribe `tools/env.sh` con todas las rutas detectadas.

## 3. Activar el entorno

```bash
source tools/env.sh
```

Añádelo a tu `~/.bashrc` si quieres que esté siempre disponible:

```bash
echo "source $(pwd)/tools/env.sh" >> ~/.bashrc
```

## 4. Verificación

```bash
./install.sh --doctor
```

Comprueba Java, Hadoop, Spark, el comando `hive`, PostgreSQL, Airflow, HDFS y
los servicios. Debe terminar con `0 fallos`.

Comprobaciones manuales:

```bash
java -version
hdfs version
hdfs dfs -ls /
spark-submit --version
hive -e "SHOW DATABASES"
```

## 5. Variables de configuración

| Variable | Por defecto | Uso |
|---|---|---|
| `BIGDATA_TOOLS_DIR` | `tools` | dónde se instalan las herramientas |
| `BIGDATA_HDFS_ROOT` | `tools/hdfs` | datos de NameNode y DataNode |
| `BIGDATA_DOWNLOADS` | `$BIGDATA_TOOLS_DIR/downloads` | caché de tarballs |
| `BIGDATA_LOG_DIR` | `$BIGDATA_TOOLS_DIR/logs` | logs de servicios |
| `BIGDATA_HIVE_MODE` | `spark` | `spark` (Spark SQL) o `hive` (Hive real) |

Ejemplo con otro directorio:

```bash
BIGDATA_TOOLS_DIR="$HOME/bigdata" ./install.sh
```

Versiones: edita `config/versions.env` o exporta `JAVA_URL`, `HADOOP_URL`,
`SPARK_URL`, `HIVE_URL`, etc.

## 6. HDFS

`hdfs.sh` deja HDFS listo en `hdfs://localhost:8020`. Si los demonios están
parados, arráncalos y sal del modo seguro:

```bash
hdfs --daemon start namenode
hdfs --daemon start datanode
hdfs dfsadmin -safemode leave
```

Interfaz web: <http://localhost:9870>.

## 7. Hive real frente a Spark SQL

- Por defecto `hive` usa **Spark SQL**, con un metastore Derby local al
  directorio desde el que ejecutas el comando. Es lo que usan los proyectos y
  evita depender de servicios extra.
- Si instalaste Hive real y quieres usarlo:

```bash
export BIGDATA_HIVE_MODE=hive
source tools/env.sh
hive -e "SHOW DATABASES"
```

Detalles verificados:

- Hive 4.0.1 se ejecuta con **Java 11** (`JAVA11_HOME`), instalado por el
  propio instalador. La CLI `hive` de Hive 4 no admite `-e` sin HiveServer2,
  así que el wrapper usa **Beeline en modo embebido** (`jdbc:hive2://`), que sí
  admite `-e`, `-f` y el modo interactivo.
- El metastore Derby está en `tools/hive/metastore_db` y su esquema se
  inicializa con `schematool` la primera vez.

## 8. PostgreSQL y Airflow

- PostgreSQL escucha en `localhost:5432` con el usuario del sistema.
- Airflow se instala en `tools/venv-airflow`, pero **cada proyecto
  define su propio `AIRFLOW_HOME`, base de datos y puerto**. El venv solo aporta
  el binario `airflow`.

Ejemplo de arranque aislado para un proyecto:

```bash
export AIRFLOW_HOME="$PWD/.airflow"
export AIRFLOW__CORE__DAGS_FOLDER="$PWD/dags"
export AIRFLOW__CORE__EXECUTOR=LocalExecutor
export AIRFLOW__CORE__LOAD_EXAMPLES=False
export AIRFLOW__DATABASE__SQL_ALCHEMY_CONN="sqlite:///$PWD/.airflow/airflow.db"
"$AIRFLOW_VENV/bin/airflow" db migrate
AIRFLOW__WEBSERVER__WEB_SERVER_PORT=8083 "$AIRFLOW_VENV/bin/airflow" standalone
```

## 9. Problemas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| `hdfs: command not found` | entorno no cargado | `source tools/env.sh` |
| `Connection refused` en `:8020` | demonios parados | arranca `namenode` y `datanode` |
| `Name node is in safe mode` | HDFS en modo seguro | `hdfs dfsadmin -safemode leave` |
| `hive: command not found` | falta `tools/bin` en `PATH` | vuelve a cargar `env.sh` |
| `hive -e` falla con "No current connection" en modo real | la CLI de Hive 4 necesita HiveServer2 | el wrapper ya usa Beeline embebido con `BIGDATA_HIVE_MODE=hive`; no llames a `$HIVE_HOME/bin/hive` directamente |
| `Failed to create database ... metastore_db` | el directorio Derby existe sin esquema | borra `tools/hive/metastore_db` y vuelve a ejecutar `install.sh` |
| Airflow no arranca | falta inicializar su DB | `airflow db migrate` con tu `AIRFLOW_HOME` |
| Spark no arranca | `JAVA_HOME` incorrecto | carga `env.sh` y revisa `spark-env.sh` |
