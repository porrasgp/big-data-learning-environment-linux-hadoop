# `data/` — dataset de Pokémon

Contiene el CSV que usa el productor para simular batallas. No se genera en
tiempo de ejecución: es la entrada estática del pipeline.

| Archivo | Filas | Uso |
|---|---:|---|
| `pokemon_dataset.csv` | 1.025 | Catálogo de Pokémon leído por `producer/producer.py` |

## Columnas

| Columna | Descripción |
|---|---|
| `id` | Identificador numérico |
| `name` | Nombre |
| `types` | Tipos separados por `|`; el productor usa el primero |
| `total` | Suma de estadísticas base |
| `hp`, `attack`, `defense`, `sp_atk`, `sp_def`, `speed` | Estadísticas base |
| `height_m`, `weight_kg`, `base_experience` | Metadatos |
| `abilities` | Habilidades separadas por `|` |

## Origen

El dataset se reutiliza del proyecto
[PokeAPI---pokemondb](https://github.com/porrasgp/PokeAPI---pokemondb).
Revisa la licencia de ese repositorio antes de redistribuirlo.

El productor solo necesita `id`, `name`, `types`, `total` y las estadísticas de
combate. El resto de columnas se conserva para consultas o ejercicios.
