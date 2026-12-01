"""Job de Spark Structured Streaming: procesa las batallas que llegan por Kafka.

Lee el topic `pokemon.battles` y lanza TRES consultas en paralelo:

  1. stats_ventana   -> ventanas de 20 s (cada 10 s): batallas, rondas promedio,
                        vida restante promedio del ganador y sorpresas.  (consola)
  2. ranking         -> Top 10 de Pokémon con más victorias, acumulado histórico.
                        (consola)
  3. alertas         -> batallas "sorpresa" (ganó el Pokémon de menor poder total),
                        reenviadas al topic `pokemon.alerts`.   (Kafka)

Variables de entorno (opcionales):
    KAFKA_BOOTSTRAP   (default: localhost:9092)
    INPUT_TOPIC       (default: pokemon.battles)
    ALERT_TOPIC       (default: pokemon.alerts)
    CHECKPOINT_DIR    (default: /tmp/pokemon-checkpoints)
    STARTING_OFFSETS  latest | earliest   (default: latest)
    SPARK_MASTER      Si se define, se usa como master (ej. local[2]); si no, lo decide spark-submit.
"""
import os

from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import (BooleanType, DoubleType, IntegerType, StringType, StructField, StructType)

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "localhost:9092")
INPUT_TOPIC = os.getenv("INPUT_TOPIC", "pokemon.battles")
ALERT_TOPIC = os.getenv("ALERT_TOPIC", "pokemon.alerts")
CHECKPOINT_DIR = os.getenv("CHECKPOINT_DIR", "/tmp/pokemon-checkpoints")
STARTING_OFFSETS = os.getenv("STARTING_OFFSETS", "latest")
TRIGGER = "10 seconds"      # cada cuánto procesa Spark un micro-lote

# Esquema del JSON que emite el productor. Declararlo evita inferirlo (más rápido y seguro).
BATTLE_SCHEMA = StructType([
    StructField("battle_id", StringType()),
    StructField("sequence", IntegerType()),
    StructField("event_time", StringType()),
    StructField("winner_id", IntegerType()),
    StructField("winner_name", StringType()),
    StructField("winner_type", StringType()),
    StructField("winner_total", IntegerType()),
    StructField("loser_id", IntegerType()),
    StructField("loser_name", StringType()),
    StructField("loser_type", StringType()),
    StructField("loser_total", IntegerType()),
    StructField("rounds", IntegerType()),
    StructField("winner_hp_left_pct", DoubleType()),
    StructField("upset", BooleanType()),
])


def build_session() -> SparkSession:
    builder = (SparkSession.builder.appName("pokemon-streaming")
               .config("spark.sql.shuffle.partitions", "4")          # el volumen es pequeño
               .config("spark.sql.session.timeZone", "UTC"))
    if os.getenv("SPARK_MASTER"):
        builder = builder.master(os.environ["SPARK_MASTER"])
    return builder.getOrCreate()


def read_battles(spark: SparkSession):
    """Fuente: Kafka. Devuelve un DataFrame infinito con una fila por batalla."""
    raw = (spark.readStream.format("kafka")
           .option("kafka.bootstrap.servers", KAFKA_BOOTSTRAP)
           .option("subscribe", INPUT_TOPIC)
           .option("startingOffsets", STARTING_OFFSETS)
           .option("failOnDataLoss", "false")
           .load())
    # Kafka entrega key/value como binario: el value es nuestro JSON.
    return (raw.select(F.from_json(F.col("value").cast("string"), BATTLE_SCHEMA).alias("b"))
            .select("b.*")
            .withColumn("event_time", F.to_timestamp("event_time")))


def main() -> None:
    spark = build_session()
    spark.sparkContext.setLogLevel("WARN")
    battles = read_battles(spark)

    # 1) Ventanas deslizantes de 20 s que avanzan cada 10 s (cada batalla cae en 2 ventanas).
    #    El watermark dice cuánto esperar a eventos tardíos antes de cerrar una ventana.
    stats_ventana = (battles
                     .withWatermark("event_time", "10 seconds")
                     .groupBy(F.window("event_time", "20 seconds", "10 seconds"))
                     .agg(F.count("*").alias("batallas"),
                          F.round(F.avg("rounds"), 1).alias("rondas_prom"),
                          F.round(F.avg("winner_hp_left_pct"), 1).alias("vida_ganador_pct"),
                          F.sum(F.col("upset").cast("int")).alias("sorpresas"))
                     .select(F.col("window.start").alias("desde"), F.col("window.end").alias("hasta"),
                             "batallas", "rondas_prom", "vida_ganador_pct", "sorpresas"))
    q1 = (stats_ventana.writeStream.queryName("stats_ventana")
          .outputMode("update").format("console").option("truncate", "false")
          .option("checkpointLocation", f"{CHECKPOINT_DIR}/stats_ventana")
          .trigger(processingTime=TRIGGER).start())

    # 2) Ranking histórico: estado acumulado, "complete" reimprime la tabla entera cada lote.
    ranking = (battles.groupBy("winner_name", "winner_type")
               .agg(F.count("*").alias("victorias"))
               .orderBy(F.desc("victorias"), "winner_name").limit(10))
    q2 = (ranking.writeStream.queryName("ranking")
          .outputMode("complete").format("console").option("truncate", "false")
          .option("checkpointLocation", f"{CHECKPOINT_DIR}/ranking")
          .trigger(processingTime=TRIGGER).start())

    # 3) Alertas: filtrar y devolver a Kafka (Kafka exige columnas `key` y `value`).
    alertas = (battles.filter("upset")
               .select(F.col("winner_type").alias("key"),
                       F.to_json(F.struct("battle_id", "event_time", "winner_name", "winner_total",
                                          "loser_name", "loser_total", "rounds")).alias("value")))
    q3 = (alertas.writeStream.queryName("alertas")
          .format("kafka").option("kafka.bootstrap.servers", KAFKA_BOOTSTRAP)
          .option("topic", ALERT_TOPIC)
          .option("checkpointLocation", f"{CHECKPOINT_DIR}/alertas")
          .trigger(processingTime=TRIGGER).start())

    spark.streams.awaitAnyTermination()


if __name__ == "__main__":
    main()
