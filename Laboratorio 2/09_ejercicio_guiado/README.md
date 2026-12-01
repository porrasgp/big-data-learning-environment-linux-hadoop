# `09_ejercicio_guiado/` — scripts del laboratorio

Scripts de consola para construir una base SQLite y practicar consultas SQL
sobre los datos curados de Open Library.

| Archivo | Función |
|---|---|
| `consumir_datos.py` | Crea `../data/ejercicio.sqlite` desde `../data/export/<tabla>/part-*.csv` |
| `consultas_consola.py` | Ejecuta 10 consultas con enunciado, SQL y resultados |

## Cargar la base

```bash
cd "Laboratorio 2"
python3 09_ejercicio_guiado/consumir_datos.py --guiado --reiniciar
```

El script define el esquema de las 13 tablas, las claves primarias y foráneas,
los `CHECK` y los índices. Si encuentra `05_carga_postgres/tablas.py`, importa
desde ahí la definición de columnas; si no, usa una copia incorporada idéntica.

## Ejecutar consultas

```bash
python3 09_ejercicio_guiado/consultas_consola.py
python3 09_ejercicio_guiado/consultas_consola.py --listar
python3 09_ejercicio_guiado/consultas_consola.py --id 5
python3 09_ejercicio_guiado/consultas_consola.py --reto
```

`--listar` no abre la base. Los demás modos necesitan que exista
`../data/ejercicio.sqlite`.

## Rutas por defecto

| Recurso | Ruta |
|---|---|
| CSV de entrada | `../data/export/<tabla>/part-*.csv` |
| Base SQLite | `../data/ejercicio.sqlite` |

Puedes cambiarlas con `--csv` y `--db`.

## Requisitos

Python 3.9+ y `sqlite3` (biblioteca estándar). No hace falta instalar nada.

El procedimiento completo y la lista de tablas están en
[`../MANUAL_EJECUCION.md`](../MANUAL_EJECUCION.md).
