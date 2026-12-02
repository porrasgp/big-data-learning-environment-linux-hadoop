# Manual de ejecución — bigdata-installer

Instala y configura el stack de big data que usan los proyectos de este
repositorio: Java, Hadoop y HDFS, Spark, Hive, PostgreSQL y Airflow. Todo queda
dentro del repositorio, en `projects/bigdata-installer/tools/`, sin `sudo`.

## 1. Requisitos

- Linux con `bash`, `curl`, `tar`, `python3` (3.9 o superior) y el módulo `venv`.
- Conexión a internet para la primera instalación (descarga unos 2 GB).
- Unos 8 GB de disco libres dentro del repositorio.
- Puerto `5432` libre para PostgreSQL y `8020`/`9870` para HDFS.

Todos los comandos parten del directorio del instalador:

```bash
cd projects/bigdata-installer
```

## 2. Estructura

```text
projects/bigdata-installer/
|-- install.sh            # instalador idempotente
|-- config/versions.env   # versiones y URLs de descarga
|-- lib/                  # módulos: java, hadoop, hdfs, spark, hive, python, postgres, airflow
|-- bin/
|   |-- env.sh            # carga el entorno en la terminal
|   |-- hive              # comando hive (Spark SQL por defecto)
|   `-- doctor.sh         # diagnóstico del stack
|-- docs/INSTALL.md       # guía técnica de instalación
`-- tools/                # todo lo instalado (ignorado por git)
    |-- jdk-17.0.21+9, amazon-corretto-11*   # Java 17 y Java 11
    |-- hadoop-3.5.0, spark-3.5.5-bin-hadoop3
    |-- apache-hive-4.0.1-bin, hive -> apache-hive-4.0.1-bin
    |-- hdfs/             # datos de NameNode y DataNode
    |-- pgdata/           # clúster de PostgreSQL
    |-- venv-pg/          # binarios de PostgreSQL (pgserver)
    |-- venv-airflow/     # Apache Airflow
    |-- venv-bigdata/, venv-pgtest/, venv-pgadmin/
    |-- downloads/        # caché de descargas
    `-- env.sh            # generado por install.sh
```

## 3. Instalación completa

```bash
./install.sh
```

El instalador ejecuta estos módulos en orden. Cada uno detecta lo que ya existe
y solo instala lo que falta:

| Módulo | Qué hace |
|---|---|
| Java 17 | detecta o descarga Amazon Corretto 17 |
| Hadoop | detecta o descarga Hadoop 3.5.0 y escribe su configuración |
| HDFS | formatea el NameNode solo si no hay metadatos, arranca los demonios y sale del modo seguro |
| Spark | detecta o descarga Spark 3.5.5 |
| Python | comprueba Python 3.9+ y `venv` |
| Hive | descarga Java 11 y Hive 4.0.1, y crea el metastore Derby |
| PostgreSQL | instala los binarios con `pgserver`, inicializa `pgdata` y arranca el servicio |
| Airflow | crea `venv-airflow` con Apache Airflow 2.10.5 |

Al terminar escribe `tools/env.sh` y muestra un resumen. La primera ejecución
tarda varios minutos por las descargas; las siguientes son casi inmediatas.

Para instalar menos componentes:

| Comando | Instala |
|---|---|
| `./install.sh --minimal` | Java, Hadoop/HDFS y Spark |
| `./install.sh --without-hive` | todo menos Hive real |
| `./install.sh --without-postgres` | todo menos PostgreSQL |
| `./install.sh --without-airflow` | todo menos Airflow |
| `./install.sh --doctor` | solo comprueba el estado |
| `./install.sh --help` | muestra las opciones |

## 4. Verificación

```bash
./install.sh --doctor
```

Debe terminar con `Resumen: 9 ok, 0 fallos`. Comprueba:

- herramientas: Java 17, Hadoop, Spark, `hive` (Spark SQL), Hive real, PostgreSQL y Airflow;
- servicios: HDFS responde y PostgreSQL responde.

Comprobación manual rápida:

```bash
source tools/env.sh
java -version
hdfs dfs -ls /
spark-submit --version
```

## 5. Cargar el entorno

Cada terminal donde vayas a usar el stack necesita el entorno:

```bash
source tools/env.sh
```

Desde otro directorio, usa el cargador del instalador:

```bash
source projects/bigdata-installer/bin/env.sh
```

Esto añade al `PATH` `java`, `hdfs`, `hadoop`, `spark-submit`, `spark-sql`,
`hive`, `psql` y `airflow`, y exporta `JAVA_HOME`, `HADOOP_HOME`, `SPARK_HOME`,
`HIVE_HOME`, `PGBIN`, `PGDATA` y `AIRFLOW_VENV`.

## 6. Versiones instaladas

| Componente | Versión | Fuente |
|---|---|---|
| Java | 17 (Amazon Corretto) | `JAVA_URL` |
| Java para Hive | 11 (Amazon Corretto) | `JAVA11_URL` |
| Hadoop y HDFS | 3.5.0 | `HADOOP_URL` |
| Spark | 3.5.5 (Hadoop 3) | `SPARK_URL` |
| Hive | 4.0.1 | `HIVE_URL` |
| Airflow | 2.10.5 | `AIRFLOW_VERSION` |
| PostgreSQL | 16.2 (pgserver 0.1.4) | `venv-pg` |

Para cambiar una versión edita `config/versions.env` o exporta la variable
antes de ejecutar `install.sh`.

## 7. HDFS

HDFS queda en `hdfs://localhost:8020`, con datos en `tools/hdfs/`. El instalador
lo arranca solo. Si los demonios están parados:

```bash
source tools/env.sh
hdfs --daemon start namenode
hdfs --daemon start datanode
hdfs dfsadmin -safemode leave
```

Comprueba con `jps` (deben aparecer `NameNode` y `DataNode`) y con
`hdfs dfs -ls /`. Interfaz web: <http://localhost:9870>.

> Los metadatos del NameNode (`tools/hdfs/namenode`) no se borran al reinstalar.
> Si los borras, HDFS se formatea de nuevo y pierdes los datos.

## 8. Hive real frente a Spark SQL

El comando `hive` tiene dos modos:

- **Spark SQL (por defecto).** `hive` ejecuta `spark-sql` con un metastore Derby
  local al directorio desde el que lo lanzas. Es lo que usan los proyectos.
- **Hive real.** Con `BIGDATA_HIVE_MODE=hive`, `hive` ejecuta Beeline en modo
  embebido (`jdbc:hive2://`). El metastore Derby está en `tools/hive/metastore_db`.

```bash
source tools/env.sh
BIGDATA_HIVE_MODE=hive hive -e "SHOW DATABASES;"
```

> La CLI `hive` de Hive 4 no admite `-e` sin HiveServer2; por eso el modo real
> usa Beeline. Hive 4.0.1 se probó con Java 11, que el instalador descarga aparte.

### Salida limpia de Spark

El instalador escribe `tools/spark-3.5.5-bin-hadoop3/conf/log4j2.properties`
con `rootLogger.level = WARN` y sube a `ERROR` los avisos inofensivos de Hadoop
y Hive. Si ya tienes un `log4j2.properties` propio, el instalador no lo
sobrescribe. Para ver todos los mensajes de Spark, cambia `rootLogger.level` a
`INFO`; para volver a la configuración del instalador, vuelve a ejecutar
`./install.sh` tras borrar el archivo.


## 9. PostgreSQL y Airflow

PostgreSQL escucha en `localhost:5432` con el usuario del sistema (`PGUSER`) y
su base del mismo nombre. El instalador lo arranca con `pg_ctl`. Para pararlo:

```bash
source tools/env.sh
"$PGBIN/pg_ctl" -D "$PGDATA" stop
```

Airflow queda instalado en `tools/venv-airflow`, pero **cada proyecto define su
propio `AIRFLOW_HOME`, base de datos y puerto**. El venv solo aporta el comando:

```bash
export AIRFLOW_HOME="$PWD/.airflow"
export AIRFLOW__CORE__DAGS_FOLDER="$PWD/dags"
export AIRFLOW__CORE__EXECUTOR=LocalExecutor
export AIRFLOW__CORE__LOAD_EXAMPLES=False
export AIRFLOW__DATABASE__SQL_ALCHEMY_CONN="sqlite:///$PWD/.airflow/airflow.db"
airflow db migrate
AIRFLOW__WEBSERVER__WEB_SERVER_PORT=8083 airflow standalone
```

Los proyectos usan estos puertos: `prediccion` en Docker `8080`,
`ETL_Airflow_Hive` en local `8083`, `bigdata-openlibrary` `8081` y
`pokemon-streaming` `8082`.

## 10. Variables de configuración

| Variable | Por defecto | Uso |
|---|---|---|
| `BIGDATA_TOOLS_DIR` | `tools/` del instalador | dónde se instalan las herramientas |
| `BIGDATA_HDFS_ROOT` | `tools/hdfs` | datos de NameNode y DataNode |
| `BIGDATA_DOWNLOADS` | `tools/downloads` | caché de descargas |
| `BIGDATA_LOG_DIR` | `tools/logs` | logs de servicios |
| `BIGDATA_HIVE_MODE` | `spark` | `spark` o `hive` (Hive real) |
| `PGHOST`, `PGPORT` | `localhost`, `5432` | servidor PostgreSQL |

## 11. Desinstalar o reinstalar

- Para reinstalar sin perder datos, vuelve a ejecutar `./install.sh`. No formatea
  HDFS si ya existen metadatos.
- Para borrar todo lo instalado: para HDFS y PostgreSQL y después
  `rm -rf tools`. Perderás los datos de HDFS y de PostgreSQL.
- Si mueves `tools/` a otra ruta, los scripts de las venvs conservan la ruta
  antigua. Borra las venvs afectadas (`tools/venv-*`) y vuelve a ejecutar
  `./install.sh`.

## 12. Problemas frecuentes

| Síntoma | Causa probable | Solución |
|---|---|---|
| `hdfs: command not found` | el entorno no está cargado | `source tools/env.sh` |
| `Connection refused` en `:8020` | demonios de HDFS parados | arranca `namenode` y `datanode` (sección 7) |
| `Name node is in safe mode` | HDFS en modo seguro | `hdfs dfsadmin -safemode leave` |
| `hive -e` dice "No current connection" | el modo real usa la CLI de Hive 4 | usa `BIGDATA_HIVE_MODE=hive` (sección 8) |
| `Failed to create database ... metastore_db` | el directorio Derby existe sin esquema | borra `tools/hive/metastore_db` y ejecuta `./install.sh` |
| `airflow: command not found` o error de intérprete | el venv apunta a una ruta antigua | borra `tools/venv-airflow` y ejecuta `./install.sh` |
| PostgreSQL no arranca | puerto 5432 ocupado por otro servidor | detén el otro servidor o exporta `PGPORT` |
| `no pude descargar ...` | sin conexión o URL cambiada | revisa la red y `config/versions.env` |
| `falta el módulo venv` | falta `python3-venv` | instala el paquete de tu distribución |

## 13. Documentación relacionada

- [`README.md`](README.md): descripción general del instalador.
- [`docs/INSTALL.md`](docs/INSTALL.md): detalles técnicos de la instalación.
- [`../README.md`](../README.md): índice de proyectos.
