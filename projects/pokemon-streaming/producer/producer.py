"""Productor: emite UN resultado de batalla Pokémon cada 2 segundos a Kafka.

Cada mensaje es un JSON plano (una batalla completa ya simulada). Spark lo
consumirá después con Structured Streaming.

Variables de entorno (todas opcionales):
    KAFKA_BOOTSTRAP   Dirección del broker        (default: localhost:9092)
    TOPIC             Topic de destino            (default: pokemon.battles)
    INTERVAL_SECONDS  Segundos entre mensajes     (default: 2)
    DATA_PATH         CSV con los Pokémon         (default: ../data/pokemon_dataset.csv)
    MAX_EVENTS        0 = infinito                (default: 0)
"""
import csv
import json
import logging
import os
import random
import signal
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

from confluent_kafka import Producer
from confluent_kafka.admin import AdminClient

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "localhost:9092")
TOPIC = os.getenv("TOPIC", "pokemon.battles")
INTERVAL_SECONDS = float(os.getenv("INTERVAL_SECONDS", "2"))
MAX_EVENTS = int(os.getenv("MAX_EVENTS", "0"))
DATA_PATH = Path(os.getenv("DATA_PATH", Path(__file__).resolve().parent.parent / "data" / "pokemon_dataset.csv"))

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
log = logging.getLogger("producer")

running = True


def _stop(*_):
    global running
    running = False


def load_pokemon(path: Path) -> list[dict]:
    """Lee el CSV y deja solo lo necesario para simular batallas."""
    pokemon = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            pokemon.append({
                "id": int(row["id"]),
                "name": row["name"],
                "type": row["types"].split("|")[0],          # tipo principal
                "total": int(row["total"]),
                "hp": int(row["hp"]), "attack": int(row["attack"]), "defense": int(row["defense"]),
                "sp_atk": int(row["sp_atk"]), "sp_def": int(row["sp_def"]), "speed": int(row["speed"]),
            })
    return pokemon


def hit(attacker: dict, defender: dict) -> int:
    """Daño de un golpe (fórmula simplificada de nivel 50, usa el mejor de ataque físico/especial)."""
    if attacker["attack"] >= attacker["sp_atk"]:
        atk, dfn = attacker["attack"], defender["defense"]
    else:
        atk, dfn = attacker["sp_atk"], defender["sp_def"]
    base = ((2 * 50 / 5 + 2) * 70 * atk / max(dfn, 1)) / 50 + 2
    return max(1, int(base * random.uniform(0.85, 1.0)))


def simulate_battle(a: dict, b: dict, seq: int) -> dict:
    """Simula un combate por turnos (el más rápido golpea primero) y devuelve el resultado."""
    hp = {a["id"]: a["hp"] * 2 + 60, b["id"]: b["hp"] * 2 + 60}   # PS a nivel 50
    max_hp = dict(hp)
    first, second = (a, b) if a["speed"] >= b["speed"] else (b, a)

    rounds = 0
    while rounds < 100 and hp[a["id"]] > 0 and hp[b["id"]] > 0:
        rounds += 1
        for atk, dfn in ((first, second), (second, first)):
            hp[dfn["id"]] -= hit(atk, dfn)
            if hp[dfn["id"]] <= 0:
                break

    winner, loser = (a, b) if hp[a["id"]] > hp[b["id"]] else (b, a)
    return {
        "battle_id": str(uuid.uuid4()),
        "sequence": seq,
        "event_time": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
        "winner_id": winner["id"], "winner_name": winner["name"], "winner_type": winner["type"], "winner_total": winner["total"],
        "loser_id": loser["id"], "loser_name": loser["name"], "loser_type": loser["type"], "loser_total": loser["total"],
        "rounds": rounds,
        "winner_hp_left_pct": round(max(hp[winner["id"]], 0) / max_hp[winner["id"]] * 100, 1),
        # "Sorpresa": ganó el Pokémon con menor poder total (ocurre en ~1 de cada 9 batallas)
        "upset": winner["total"] < loser["total"],
    }


def wait_for_kafka(timeout: int = 90) -> None:
    """Espera a que el broker responda (en Docker el productor arranca antes que Kafka)."""
    admin = AdminClient({"bootstrap.servers": KAFKA_BOOTSTRAP})
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            admin.list_topics(timeout=5)
            log.info(f"Kafka disponible en {KAFKA_BOOTSTRAP}")
            return
        except Exception as e:
            log.warning(f"Esperando a Kafka ({KAFKA_BOOTSTRAP})... {e}")
            time.sleep(3)
    raise SystemExit("Kafka no respondió a tiempo")


def on_delivery(err, msg) -> None:
    if err is not None:
        log.error(f"Entrega fallida: {err}")


def main() -> None:
    signal.signal(signal.SIGINT, _stop)
    signal.signal(signal.SIGTERM, _stop)

    pokemon = load_pokemon(DATA_PATH)
    log.info(f"{len(pokemon)} Pokémon cargados desde {DATA_PATH}")
    wait_for_kafka()
    producer = Producer({"bootstrap.servers": KAFKA_BOOTSTRAP, "linger.ms": 5, "acks": "all"})

    seq = 0
    next_tick = time.monotonic()
    while running and (MAX_EVENTS == 0 or seq < MAX_EVENTS):
        seq += 1
        a, b = random.sample(pokemon, 2)
        event = simulate_battle(a, b, seq)

        # La clave decide la partición: mismos tipos ganadores -> misma partición.
        producer.produce(TOPIC, key=event["winner_type"], value=json.dumps(event), on_delivery=on_delivery)
        producer.poll(0)
        log.info(f"#{seq:<4} {event['winner_name']} ({event['winner_type']}) venció a {event['loser_name']} "
                 f"en {event['rounds']} rondas{'  <-- SORPRESA' if event['upset'] else ''}")

        # Reloj monotónico: evita que el intervalo se acumule con la demora de cada iteración
        next_tick += INTERVAL_SECONDS
        time.sleep(max(0.0, next_tick - time.monotonic()))

    log.info("Cerrando productor, vaciando mensajes pendientes...")
    producer.flush(10)


if __name__ == "__main__":
    main()
