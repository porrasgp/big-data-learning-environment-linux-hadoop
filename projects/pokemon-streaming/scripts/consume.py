"""Lee un topic de Kafka y lo imprime. Útil para ver los mensajes crudos o las alertas.

Uso:
    python scripts/consume.py pokemon.battles
    python scripts/consume.py pokemon.alerts --from-beginning
"""
import argparse
import os
import uuid

from confluent_kafka import Consumer

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("topic", help="Topic a leer (pokemon.battles o pokemon.alerts)")
parser.add_argument("--bootstrap", default=os.getenv("KAFKA_BOOTSTRAP", "localhost:9092"))
parser.add_argument("--from-beginning", action="store_true", help="Leer desde el primer mensaje")
args = parser.parse_args()

consumer = Consumer({
    "bootstrap.servers": args.bootstrap,
    "group.id": f"consola-{uuid.uuid4().hex[:8]}",       # grupo nuevo en cada ejecución
    "auto.offset.reset": "earliest" if args.from_beginning else "latest",
})
consumer.subscribe([args.topic])
print(f"Escuchando '{args.topic}' en {args.bootstrap}  (Ctrl+C para salir)")
try:
    while True:
        msg = consumer.poll(1.0)
        if msg is None:
            continue
        if msg.error():
            print("ERROR:", msg.error())
            continue
        print(f"[partición {msg.partition()} | offset {msg.offset()} | clave {msg.key().decode() if msg.key() else '-'}] "
              f"{msg.value().decode()}")
except KeyboardInterrupt:
    pass
finally:
    consumer.close()
