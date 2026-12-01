# `producer/` — productor de batallas

Programa que simula una batalla Pokémon y publica el resultado en Kafka cada 2
segundos.

| Archivo | Función |
|---|---|
| `producer.py` | Carga el CSV, simula el combate y produce JSON en `pokemon.battles` |
| `Dockerfile` | Imagen Python 3.12 con `confluent-kafka` y el dataset |
| `requirements.txt` | Dependencia `confluent-kafka` |

## Variables de entorno

| Variable | Default | Descripción |
|---|---|---|
| `KAFKA_BOOTSTRAP` | `localhost:9092` | Broker de Kafka |
| `TOPIC` | `pokemon.battles` | Topic de salida |
| `INTERVAL_SECONDS` | `2` | Segundos entre mensajes |
| `MAX_EVENTS` | `0` | `0` = infinito |
| `DATA_PATH` | `../data/pokemon_dataset.csv` | CSV de Pokémon |

## Ejecución local

Necesita un Kafka accesible y el CSV en `data/`:

```bash
cd projects/pokemon-streaming
python3 -m venv .venv
source .venv/bin/activate
pip install -r producer/requirements.txt

KAFKA_BOOTSTRAP=localhost:9092 python producer/producer.py
```

Para emitir solo 20 batallas y terminar:

```bash
MAX_EVENTS=20 python producer/producer.py
```

## Qué publica

Un JSON por batalla con `battle_id`, `sequence`, `event_time`, datos del ganador
y del perdedor, `rounds`, `winner_hp_left_pct` y `upset`. La clave del mensaje es
`winner_type`, así que las batallas ganadas por un mismo tipo van a la misma
partición y conservan el orden.

El contenedor se construye desde la raíz del proyecto porque el `Dockerfile`
copia `producer/` y `data/`. Lo lanza `docker-compose.yml` como servicio
`producer`.
