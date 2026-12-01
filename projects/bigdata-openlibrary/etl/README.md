# `etl/` — transformaciones Medallion

Scripts de PySpark que construyen las capas bronze, silver y gold. Se ejecutan
en orden y comparten configuración y utilidades.

| Archivo | Función |
|---|---|
| `common.py` | Rutas del proyecto, `SparkSession` y lectura/escritura CSV |
| `01_bronze.py` | Copia exacta de `data/*.csv` a `data/bronze/` y escribe `_MANIFEST.csv` con SHA-256 |
| `02_silver.py` | Limpia, valida, deduplica y tipa; guarda los rechazos en `data/silver/_rechazados/` |
| `03_gold.py` | Construye el modelo estrella: dos dimensiones, dos hechos y un resumen |

## Ejecución

```bash
cd projects/bigdata-openlibrary
source entorno.sh
ol_detectar_venv "pyspark"

python3 etl/01_bronze.py
python3 etl/02_silver.py
python3 etl/03_gold.py
```

El lanzador [`../ejecutar_todo.sh`](../ejecutar_todo.sh) hace lo mismo, además de
convertir los dumps si hace falta.

## Reglas principales de silver

- Claves con formato de Open Library (`/works/OL...W`, `/books/OL...M`,
  `/authors/OL...A`).
- `revision` entera y mayor que cero.
- Fechas convertibles a `date`; valoraciones entre 1 y 5.
- Se conserva la última revisión de cada clave.
- Las filas inválidas no se borran: se guardan con un motivo en
  `_rechazados/`.

## Salidas

| Fase | Destino |
|---|---|
| Bronze | `data/bronze/` + `_MANIFEST.csv` |
| Silver | `data/silver/` + `_rechazados/` |
| Gold | `data/gold/dim_obra.csv`, `dim_fecha.csv`, `fact_valoracion.csv`, `fact_lectura.csv`, `resumen_valoraciones_anio.csv` |

Consulta [`../docs/medallion.md`](../docs/medallion.md) para el detalle de cada
capa y [`../MANUAL_EJECUCION.md`](../MANUAL_EJECUCION.md) para los conteos
esperados.
