# `spark/` — job de Structured Streaming

Job de PySpark que lee el topic `pokemon.battles` y ejecuta tres consultas en
paralelo.

| Archivo | Función |
|---|---|
| `streaming_job.py` | Ventanas, ranking histórico y alertas hacia Kafka |

## Consultas

| Consulta | Concepto | Salida |
|---|---|---|
| `stats_ventana` | Ventanas de 20 s cada 10 s y watermark de 10 s | Consola |
| `ranking` | Agregación con estado, Top 10 histórico | Consola |
| `alertas` | Filtro `upset=true` y reenvío | Topic `pokemon.alerts` |

El trigger procesa micro-lotes cada 10 segundos. El esquema JSON se declara de
forma explícita con `BATTLE_SCHEMA`.

## Variables de entorno

| Variable | Default | Descripción |
|---|---|---|
| `KAFKA_BOOTSTRAP` | `localhost:9092` | Broker de Kafka |
| `INPUT_TOPIC` | `pokemon.battles` | Topic de entrada |
| `ALERT_TOPIC` | `pokemon.alerts` | Topic de alertas |
| `CHECKPOINT_DIR` | `/tmp/pokemon-checkpoints` | Carpeta de checkpoints |
| `STARTING_OFFSETS` | `latest` | `earliest` para releer el histórico |
| `SPARK_MASTER` | — | Fuerza el master, por ejemplo `local[2]` |

## Ejecución manual

Con Spark y el conector de Kafka disponibles:

```bash
cd projects/pokemon-streaming
spark-submit \
  --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.3 \
  spark/streaming_job.py
```

En modo local:

```bash
SPARK_MASTER="local[2]" STARTING_OFFSETS=earliest \
spark-submit \
  --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.3 \
  spark/streaming_job.py
```

## Checkpoints

Cada consulta guarda su progreso en `CHECKPOINT_DIR`. Si reinicias el job,
continúa desde el último offset y conserva el estado del ranking. Si cambias el
plan de una consulta, borra los checkpoints (`make clean`) para evitar errores
de esquema.
