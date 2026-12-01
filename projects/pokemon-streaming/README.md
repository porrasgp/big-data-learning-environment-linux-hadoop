# Pokémon Streaming: Kafka + ZooKeeper + Spark

Pipeline de **streaming en tiempo real** para clase. Un productor emite una batalla Pokémon **cada 2 segundos**,
Kafka (coordinado por ZooKeeper) la transporta y **Spark Structured Streaming** la procesa.

Reutiliza el dataset de 1025 Pokémon del proyecto [PokeAPI---pokemondb](https://github.com/porrasgp/PokeAPI---pokemondb).

## Arquitectura

```
                                   ┌───────────────┐
                                   │  ZooKeeper    │  coordina el clúster de Kafka
                                   └──────┬────────┘
                                          │
┌────────────┐  1 msg / 2 s   ┌───────────▼───────────┐          ┌──────────────────────────────┐
│  Producer  │ ─────────────▶ │        Kafka          │ ───────▶ │  Spark Structured Streaming  │
│ (Python)   │  pokemon.      │  topic pokemon.battles│  lee     │  (master + worker)           │
└────────────┘  battles       │     (3 particiones)   │          │                              │
                              │  topic pokemon.alerts │ ◀─────── │  1. ventanas de 20 s  ─▶ consola
                              └───────────────────────┘ escribe  │  2. ranking histórico ─▶ consola
                                                                 │  3. alertas           ─▶ Kafka
                                                                 └──────────────────────────────┘
```

| Componente | Rol | Versión |
|---|---|---|
| **Producer** | Simula batallas y las publica como JSON cada 2 s | Python 3.12 + `confluent-kafka` |
| **ZooKeeper** | Guarda los metadatos y la elección de líder de Kafka | Confluent 7.5.3 |
| **Kafka** | Cola de mensajes distribuida y duradera | Confluent 7.5.3 (Kafka 3.5) |
| **Spark** | Procesa el flujo en micro-lotes de 10 s | 3.5.3 (Scala 2.12, Java 17) |

## Inicio rápido (Docker)

Requisitos: Docker (o Podman) con Compose. Unos 4 GB de RAM libres.

```bash
docker compose up --build -d      # o: make up
docker compose logs -f spark-job  # o: make logs-spark
```

La primera vez Spark descarga el conector de Kafka (~1 minuto). Después de unos 30 segundos verás las tablas.

Guía docente en PDF con el arranque manual paso a paso, comprobaciones y actividades: [`docs/manual-docente.pdf`](docs/manual-docente.pdf).

Los atajos `pc` (podman-compose) y `p` (podman) se cargan solos en cada terminal desde `~/.bashrc.d/pokemon-streaming.sh`. En una terminal ya abierta: `source scripts/podman-env.sh`.

| Interfaz | URL |
|---|---|
| Spark Master | <http://localhost:8080> |
| Spark Worker | <http://localhost:8081> |
| Spark Job (queries en vivo) | <http://localhost:4040> |
| Kafka UI (opcional) | <http://localhost:8085>, se levanta con `docker compose --profile ui up -d` |

Para detener todo: `docker compose down` (o `make clean` para borrar también checkpoints y datos de Kafka).

### Ver los mensajes desde tu PC

```bash
pip install confluent-kafka
python scripts/consume.py pokemon.battles                  # lo que emite el productor
python scripts/consume.py pokemon.alerts --from-beginning  # lo que Spark devuelve a Kafka
```

## ¿Qué emite el productor?

Cada 2 segundos elige 2 Pokémon al azar, simula un combate por turnos (el más veloz golpea primero) y publica
el resultado. Mensaje de ejemplo:

```json
{
  "battle_id": "525e4f73-11a3-48a2-a3a0-376d69cd78d5",
  "sequence": 14,
  "event_time": "2026-11-18T23:40:27.699Z",
  "winner_id": 589, "winner_name": "Escavalier", "winner_type": "Bug", "winner_total": 495,
  "loser_id": 601,  "loser_name": "Klinklang",   "loser_type": "Steel", "loser_total": 520,
  "rounds": 6,
  "winner_hp_left_pct": 41.2,
  "upset": true
}
```

- `upset` es `true` cuando ganó el Pokémon con **menor poder total** (pasa en ~1 de cada 9 batallas).
- La **clave** del mensaje es `winner_type`. Kafka usa la clave para elegir la partición: todas las batallas ganadas
  por un mismo tipo caen en la misma partición y conservan su orden.
- El intervalo usa un reloj monotónico (`time.monotonic`), por lo que se mantiene en 2,000 s sin acumular deriva.

## ¿Qué hace Spark?

El job (`spark/streaming_job.py`) corre **tres consultas en paralelo** sobre el mismo flujo:

| # | Consulta | Concepto | Salida |
|---|---|---|---|
| 1 | `stats_ventana` | **Ventanas deslizantes** de 20 s cada 10 s + **watermark** | Consola |
| 2 | `ranking` | **Agregación con estado** acumulada desde el inicio (`complete`) | Consola |
| 3 | `alertas` | **Filtro** y reenvío a otro topic de Kafka | Topic `pokemon.alerts` |

### Salida esperada

```
Batch: 8                       (stats_ventana)
+-------------------+-------------------+--------+-----------+----------------+---------+
|desde              |hasta              |batallas|rondas_prom|vida_ganador_pct|sorpresas|
+-------------------+-------------------+--------+-----------+----------------+---------+
|2026-11-18 23:41:20|2026-11-18 23:41:40|5       |4.4        |58.3            |0        |
|2026-11-18 23:41:10|2026-11-18 23:41:30|10      |4.6        |51.1            |1        |
+-------------------+-------------------+--------+-----------+----------------+---------+
```

Una ventana completa contiene **10 batallas** (20 s ÷ 2 s). Es una forma fácil de comprobar que el ritmo es correcto.
Las ventanas se solapan, así que cada batalla aparece en dos.

```
Batch: 8                       (ranking)
+-----------+-----------+---------+
|winner_name|winner_type|victorias|
+-----------+-----------+---------+
|Aegislash  |Steel      |2        |
...
```

Las horas están en **UTC** (`spark.sql.session.timeZone=UTC`).

### Conceptos para explicar en clase

1. **Micro-lotes.** Spark no procesa mensaje a mensaje: cada 10 s (`TRIGGER`) toma lo que llegó (~5 batallas) y lo
   procesa como un DataFrame pequeño. Es el mismo API que el procesamiento por lotes.
2. **Esquema explícito.** `from_json` con `BATTLE_SCHEMA` evita inferir el tipo de los datos y falla de forma clara.
3. **Event time vs. processing time.** Las ventanas usan `event_time` (cuándo ocurrió la batalla), no la hora a la
   que Spark la recibió.
4. **Watermark.** `withWatermark("event_time", "10 seconds")` le dice a Spark cuánto esperar a eventos atrasados
   antes de descartar el estado de una ventana vieja. Sin él, el estado crecería para siempre.
5. **Modos de salida.** `update` (solo filas que cambiaron) para las ventanas; `complete` (toda la tabla) para el
   ranking, porque `orderBy` + `limit` sobre una agregación lo exige.
6. **Checkpoints.** Guardan los offsets leídos y el estado. Si el job se reinicia, **continúa donde se quedó**
   sin duplicar ni perder datos. Por eso hay un volumen compartido `checkpoints`.
7. **Particiones y claves** en Kafka, y por qué el topic de entrada tiene 3.

## Estructura

```
pokemon-streaming/
├── docker-compose.yml        # ZooKeeper, Kafka, Spark (master+worker+job), productor, Kafka UI
├── Makefile                  # atajos: make up / logs-spark / alerts / clean
├── producer/
│   ├── producer.py           # emite una batalla cada 2 s
│   ├── Dockerfile
│   └── requirements.txt
├── spark/
│   └── streaming_job.py      # job de Structured Streaming (3 consultas)
├── scripts/
│   ├── consume.py            # consumidor de consola para inspeccionar topics
│   ├── generar_manual.py     # regenera el PDF docente
│   └── podman-env.sh         # atajos pc / p para podman-compose
├── docs/
│   └── manual-docente.pdf    # guía de laboratorio (formato docente)
├── data/
│   └── pokemon_dataset.csv   # 1025 Pokémon (del proyecto PokeAPI---pokemondb)
└── requirements.txt          # para ejecutar sin Docker
```

## Configuración

Todo se controla con variables de entorno (ya definidas en `docker-compose.yml`).

**Productor**

| Variable | Default | Descripción |
|---|---|---|
| `KAFKA_BOOTSTRAP` | `localhost:9092` | Dirección del broker (`kafka:29092` dentro de Docker) |
| `TOPIC` | `pokemon.battles` | Topic de destino |
| `INTERVAL_SECONDS` | `2` | Segundos entre mensajes |
| `MAX_EVENTS` | `0` | Cantidad máxima de eventos (`0` = infinito) |

**Job de Spark**

| Variable | Default | Descripción |
|---|---|---|
| `KAFKA_BOOTSTRAP` | `localhost:9092` | Dirección del broker |
| `INPUT_TOPIC` / `ALERT_TOPIC` | `pokemon.battles` / `pokemon.alerts` | Topics de entrada y salida |
| `CHECKPOINT_DIR` | `/tmp/pokemon-checkpoints` | Dónde guardar el progreso |
| `STARTING_OFFSETS` | `latest` | `earliest` para procesar todo el histórico del topic |

## Ejecutar sin Docker

Requiere Java 17 y un Kafka 3.x con ZooKeeper corriendo en `localhost:9092`. (Kafka 4 ya **no** usa ZooKeeper.)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Kafka (desde la carpeta de Kafka 3.7)
bin/zookeeper-server-start.sh config/zookeeper.properties &
bin/kafka-server-start.sh config/server.properties &
bin/kafka-topics.sh --bootstrap-server localhost:9092 --create --topic pokemon.battles --partitions 3 --replication-factor 1
bin/kafka-topics.sh --bootstrap-server localhost:9092 --create --topic pokemon.alerts  --partitions 1 --replication-factor 1

# Productor
python producer/producer.py &

# Spark (modo local; con el venv activado para que encuentre pyspark)
SPARK_MASTER="local[2]" STARTING_OFFSETS=earliest \
spark-submit --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.3 spark/streaming_job.py
```

## Problemas frecuentes

| Síntoma | Causa y solución |
|---|---|
| Spark no imprime nada | Normal los primeros 30–60 s (descarga el conector). Mira `docker compose logs spark-job`. |
| `Initial job has not accepted any resources` | El worker no tiene recursos libres o no arrancó. Revisa <http://localhost:8080>. |
| `NoBrokersAvailable` / `Connection refused` desde tu PC | Kafka tarda unos 20 s en estar listo. Desde tu PC usa `localhost:9092`, nunca `kafka:29092`. |
| Cambié el job y falla al reiniciar con errores de checkpoint | El checkpoint guarda el plan de la consulta anterior. Ejecuta `make clean` para borrarlo. |
| El job solo procesa mensajes nuevos | Es el comportamiento de `STARTING_OFFSETS=latest`; usa `earliest` para releer todo el topic. |
| `topic already exists` en `kafka-init` | Inofensivo: se usa `--if-not-exists`. |

## Ejercicios sugeridos

1. Cambia `INTERVAL_SECONDS` a `0.5` y observa cómo cambia el número de batallas por ventana.
2. Agrega una consulta que cuente victorias **por tipo** en ventanas de 1 minuto.
3. Calcula el porcentaje de sorpresas acumulado (`sum(upset) / count(*)`).
4. Escribe los resultados de la consulta 1 en archivos **Parquet** (`format("parquet")`) en lugar de la consola.
5. Mata el contenedor `spark-job` (`docker kill spark-job`) y reinícialo: comprueba que el ranking continúa desde
   donde estaba gracias al checkpoint.
6. Detén el productor 30 s y observa qué pasa con el watermark y las ventanas.
7. Aumenta las particiones de `pokemon.battles` a 6 y mira cómo se reparte el trabajo en el Spark UI (puerto 4040).

## Nota sobre ZooKeeper

Las versiones modernas de Kafka (4.0+) usan **KRaft** y eliminaron ZooKeeper. Este proyecto fija Kafka 3.5
(Confluent 7.5.3) precisamente para que ZooKeeper siga formando parte de la arquitectura y se pueda estudiar.

## Manual de ejecución

El arranque paso a paso, las comprobaciones y la resolución de problemas están
en [`MANUAL_EJECUCION.md`](MANUAL_EJECUCION.md).
