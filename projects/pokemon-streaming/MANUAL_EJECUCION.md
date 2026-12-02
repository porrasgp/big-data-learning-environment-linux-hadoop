# Manual de ejecución manual — pokemon-streaming

Pipeline de streaming: un productor Python emite una batalla Pokémon cada 2
segundos, Kafka la transporta y Spark Structured Streaming la procesa y genera
alertas.

## 1. Requisitos

- Docker con Compose o Podman con `podman-compose`.
- Unos 4 GB de RAM libres.
- Puertos libres: `2181`, `9092`, `29092`, `8080`, `8081`, `4040` y, si usas la
  interfaz de Kafka, `8085`.
- Para ejecutar sin contenedores: Java 17, Kafka 3.x con ZooKeeper y Python 3.12.

Todos los comandos parten de la raíz del proyecto:

```bash
cd projects/pokemon-streaming
```

### 1.1. Java y Hadoop locales

Las herramientas se instalan una sola vez con el repositorio
[`bigdata-installer`](../bigdata-installer/), que deja Java, Hadoop,
Spark, Hive y Airflow en `../bigdata-installer/tools` y genera un `env.sh` con las rutas. En
cada terminal, cárgalo antes de usar el proyecto:

```bash
# Solo la primera vez, si aún no está instalado:
#   cd ../bigdata-installer && ./install.sh
source ../bigdata-installer/bin/env.sh
```

Comprueba que responden:

```bash
java -version
hdfs version
```

Si `hdfs dfs -ls /` falla porque los demonios están parados, arráncalos y sal
del modo seguro (el NameNode ya está formateado en `../bigdata-installer/tools/hdfs/`):

```bash
hdfs --daemon start namenode
hdfs --daemon start datanode
hdfs dfsadmin -safemode leave
```

Comprueba con `jps` (deben aparecer `NameNode` y `DataNode`) y con
`hdfs dfs -ls /`.

Este proyecto usa contenedores y no necesita Hadoop en el host; esta sección
solo aplica si ejecutas Spark directamente en la máquina (paso 6).

## 2. Camino rápido con contenedores

```bash
docker compose up --build -d
```

En esta máquina, si `docker compose` está emulado con `podman-compose`, usa el
`Makefile`, que añade los argumentos rootless:

```bash
make up
```

Ver los resultados de Spark:

```bash
docker compose logs -f spark-job
# o
make logs-spark
```

La primera vez Spark descarga el conector de Kafka; puede tardar un minuto. A
partir de unos 30 segundos aparecen las tablas de ventanas y el ranking.

## 3. Comprobar el pipeline

### 3.1. Contenedores

```bash
docker compose ps
```

Deben estar arriba `zookeeper`, `kafka`, `producer`, `spark-master`,
`spark-worker` y `spark-job`. `kafka-init` termina con código 0.

### 3.2. Topics

```bash
docker exec kafka kafka-topics \
  --bootstrap-server localhost:29092 --list
# Con Podman: podman exec kafka kafka-topics \
#   --bootstrap-server localhost:29092 --list
```

Deben aparecer `pokemon.battles` y `pokemon.alerts`.

### 3.3. Mensajes desde tu PC

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python scripts/consume.py pokemon.battles
python scripts/consume.py pokemon.alerts --from-beginning
```

Desde el host se usa `localhost:9092`; dentro de los contenedores se usa
`localhost:29092`.

### 3.4. Interfaces web

| Interfaz | URL |
|---|---|
| Spark Master | <http://localhost:8080> |
| Spark Worker | <http://localhost:8081> |
| Spark Job (consultas en vivo) | <http://localhost:4040> |
| Kafka UI opcional | <http://localhost:8085> |

Kafka UI se levanta con:

```bash
docker compose --profile ui up -d
```

## 4. Qué debe imprimir Spark

Tres consultas en paralelo:

1. `stats_ventana`: ventanas de 20 s cada 10 s con batallas, rondas promedio,
   vida restante del ganador y sorpresas.
2. `ranking`: Top 10 histórico de Pokémon con más victorias.
3. `alertas`: batallas donde ganó el Pokémon con menor poder total, reenviadas
   al topic `pokemon.alerts`.

Una ventana completa debe tener unas 10 batallas (20 s ÷ 2 s). Las ventanas se
solapan, así que cada batalla aparece en dos.

## 5. Detener y limpiar

```bash
docker compose down          # detener contenedores
docker compose down -v       # detener y borrar volúmenes y checkpoints
```

En esta máquina con Podman:

```bash
make down
make clean                   # equivale a docker compose down -v
```

Usa `down -v` o `make clean` si cambias el job y quieres que Spark empiece desde
cero. Docker puro no debe usar los atajos `make`: están pensados para
`podman-compose`.

## 6. Ejecución sin contenedores

Requiere Kafka 3.x con ZooKeeper y Java 17.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Terminal 1: ZooKeeper
bin/zookeeper-server-start.sh config/zookeeper.properties

# Terminal 2: Kafka
bin/kafka-server-start.sh config/server.properties

# Terminal 3: topics
bin/kafka-topics.sh --bootstrap-server localhost:9092 \
  --create --if-not-exists --topic pokemon.battles \
  --partitions 3 --replication-factor 1
bin/kafka-topics.sh --bootstrap-server localhost:9092 \
  --create --if-not-exists --topic pokemon.alerts \
  --partitions 1 --replication-factor 1

# Terminal 3: productor
python producer/producer.py

# Terminal 3: Spark en modo local
SPARK_MASTER="local[2]" STARTING_OFFSETS=earliest \
spark-submit \
  --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.3 \
  spark/streaming_job.py
```

## 7. Repetir desde cero

```bash
make clean
make up
make logs-spark
```

Si solo cambias el productor, no hace falta borrar los checkpoints. Si cambias
las consultas de Spark, sí: el checkpoint guarda el plan anterior.

## 8. Ejecutar con Airflow

La carpeta `airflow/` contiene una instancia propia de Airflow para controlar el
ciclo de vida del stack. No ejecuta el stream infinito como una tarea: arranca,
comprueba y detiene los contenedores.

Requisito en el host:

```bash
systemctl --user enable --now podman.socket
```

Arranque:

```bash
cd airflow
AIRFLOW_UID=$(id -u) docker compose up --build -d
```

Interfaz: <http://localhost:8082> · usuario `admin` / contraseña `admin`.

El DAG `pokemon_streaming_control` acepta `action=start|verify|stop|clean` y
`n_messages`. `start` levanta el stack con `podman-compose`, espera salud,
verifica los topics y consume alertas de ejemplo. `stop` ejecuta `down`; `clean`
ejecuta `down -v`.

```bash
docker compose exec airflow-scheduler airflow dags trigger pokemon_streaming_control \
  --conf '{"action":"start","n_messages":3}'
docker compose exec airflow-scheduler airflow dags trigger pokemon_streaming_control \
  --conf '{"action":"stop"}'
```

Detalle completo en [`airflow/README.md`](airflow/README.md).

## 9. Problemas frecuentes

| Síntoma | Causa probable | Solución |
|---|---|---|
| `hdfs: command not found` | El entorno no está cargado | `source ../bigdata-installer/bin/env.sh` |
| `Name node is in safe mode` | HDFS arrancó en modo seguro | `hdfs dfsadmin -safemode leave` |
| Spark no imprime nada | Está descargando el conector | Espera 30–60 s y mira `make logs-spark` |
| `Initial job has not accepted any resources` | Worker sin recursos | Revisa <http://localhost:8080> y los límites del worker |
| `NoBrokersAvailable` desde tu PC | Kafka aún arrancando o puerto incorrecto | Usa `localhost:9092` y espera 20 s |
| `Connection refused` dentro de contenedores | Se usó `localhost:9092` en vez de `29092` | Usa `localhost:29092` |
| Error de checkpoint al reiniciar | El plan de la consulta cambió | `make clean` y vuelve a levantar |
| Solo procesa mensajes nuevos | `STARTING_OFFSETS=latest` | Usa `earliest` para releer el topic |
| `podman-compose` falla por red | Desajuste Podman/netavark | Usa `make up`, que ya pasa `--root` y `--runroot` |

## 10. Documentación relacionada

- [`README.md`](README.md): explicación conceptual, variables y ejercicios.
- [`producer/README.md`](producer/README.md): cómo se generan las batallas.
- [`spark/README.md`](spark/README.md): consultas y checkpoints.
- [`scripts/README.md`](scripts/README.md): consumidor y utilidades.
- [`docs/manual-docente.pdf`](docs/manual-docente.pdf): guía docente en PDF.
