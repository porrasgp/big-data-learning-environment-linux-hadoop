# `scripts/` — utilidades de consola

Herramientas auxiliares para inspeccionar Kafka, regenerar el PDF docente y
preparar los atajos de Podman.

| Archivo | Función |
|---|---|
| `consume.py` | Lee un topic de Kafka y muestra partición, offset, clave y valor |
| `generar_manual.py` | Regenera `docs/manual-docente.pdf` con ReportLab |
| `podman-env.sh` | Define las funciones `pc` (podman-compose) y `p` (podman) con los argumentos rootless |

## Consumir topics

```bash
cd projects/pokemon-streaming
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python scripts/consume.py pokemon.battles
python scripts/consume.py pokemon.alerts --from-beginning
```

`--bootstrap` permite apuntar a otro broker; por defecto usa
`KAFKA_BOOTSTRAP` o `localhost:9092`.

## Regenerar el PDF docente

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install reportlab
python scripts/generar_manual.py
```

`reportlab` no está en `requirements.txt` porque solo hace falta para generar la
documentación.

## Atajos de Podman

```bash
source scripts/podman-env.sh
pc up -d
p logs -f spark-job
```

`pc` pasa a `podman-compose` el `--root` y el `--runroot` que funcionan en esta
máquina. El `Makefile` del proyecto ya los incluye.
