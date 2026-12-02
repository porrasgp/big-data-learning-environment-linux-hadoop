# bigdata-installer

Repositorio dedicado **solo a instalar y configurar** el stack de big data en
una máquina Linux. Los proyectos se ejecutan por separado y consumen este
entorno; aquí no vive ningún proyecto.

## Qué instala

| Herramienta | Versión | Modo |
|---|---|---|
| Java | 17 | obligatorio (JDK de Amazon Corretto) |
| Java | 11 | solo para Hive real (opcional) |
| Hadoop + HDFS | 3.5.0 | obligatorio |
| Spark | 3.5.5 (Hadoop 3) | obligatorio |
| Hive real | 4.0.1 | opcional, con Java 11 y metastore Derby |
| PostgreSQL | pgserver (sin sudo) | opcional |
| Apache Airflow | 2.10.5 | opcional, venv dedicado |

Todo se instala dentro del repositorio, en `projects/bigdata-installer/tools` (configurable con `BIGDATA_TOOLS_DIR`), sin
`sudo` y de forma **idempotente**: si una herramienta ya existe, se detecta y se
reutiliza.

## Uso rápido

```bash
cd projects/bigdata-installer   # desde la raíz del repositorio
./install.sh                 # instala el stack completo
./install.sh --doctor        # comprueba que todo responde
```

Solo lo mínimo (Java + Hadoop/HDFS + Spark):

```bash
./install.sh --minimal
```

Omitir componentes concretos:

```bash
./install.sh --without-hive --without-airflow
```

## Activar el entorno

El instalador genera `tools/env.sh`. Cárgalo en cada terminal:

```bash
source tools/env.sh
# o, desde cualquier ruta:
source bin/env.sh
```

Después tendrás disponibles `java`, `hdfs`, `hadoop`, `spark-submit`,
`spark-sql`, `hive`, `psql` y `airflow` según lo instalado.

## Cómo se usan los proyectos

1. Instala el stack una sola vez con este repositorio.
2. En el repositorio de proyectos, entra en **un** proyecto y ejecútalo.
3. Cada proyecto aísla lo suyo:
   - su propio venv de Python,
   - su propio metastore/warehouse de Spark,
   - su propio `AIRFLOW_HOME`, base de datos y puerto.

Hadoop y HDFS son **compartidos**: una sola instancia en `localhost:8020`.

## Comando `hive`

Por defecto `hive` es un envoltorio de **Spark SQL** (metastore Derby local),
que es lo que usan los proyectos. Para usar el Hive real instalado:

```bash
export BIGDATA_HIVE_MODE=hive
source tools/env.sh
hive -e "SHOW DATABASES"
```

## Estructura

```text
bigdata-installer/
├── install.sh            # orquestador idempotente
├── config/versions.env   # versiones y URLs
├── lib/                  # módulos: java, hadoop, hdfs, spark, hive, postgres, airflow
├── bin/
│   ├── env.sh            # source para cargar el entorno
│   ├── hive              # comando hive (Spark SQL por defecto)
│   └── doctor.sh         # diagnóstico
└── docs/INSTALL.md       # guía detallada
```

## Documentación

- [`MANUAL_EJECUCION.md`](MANUAL_EJECUCION.md) (y su [PDF](MANUAL_EJECUCION.pdf)):
  manual de ejecución con requisitos, verificación, HDFS, Hive, PostgreSQL y Airflow.
- [`docs/INSTALL.md`](docs/INSTALL.md): instalación paso a paso, variables y
  solución de problemas.
