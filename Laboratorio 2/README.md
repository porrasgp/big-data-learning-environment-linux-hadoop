# Laboratorio 2 — ejercicio guiado de SQL

Laboratorio de consultas SQL sobre una base SQLite construida a partir de los
CSV curados de Open Library. Incluye un catálogo de consultas con pistas y un
modo reto para practicar.

## Contenido

| Ruta | Qué contiene |
|---|---|
| [`09_ejercicio_guiado/`](09_ejercicio_guiado/) | Scripts para cargar la base SQLite y ejecutar las consultas |
| `rubrica.md` | Criterios de evaluación del proyecto final (100 puntos) |
| `rubrica.pdf` | Versión imprimible de la rúbrica |
| `rubrica.docx` | Versión editable de la rúbrica |

## Inicio rápido

```bash
cd "Laboratorio 2"

# Solo ver el catálogo de consultas, sin base de datos
python3 09_ejercicio_guiado/consultas_consola.py --listar
```

Para ejecutar las consultas hace falta generar antes la base:

```bash
python3 09_ejercicio_guiado/consumir_datos.py --guiado --reiniciar
python3 09_ejercicio_guiado/consultas_consola.py
```

`consumir_datos.py` espera los CSV en `data/export/<tabla>/part-*.csv`. Si esa
carpeta no existe, revisa la sección de datos del
[`MANUAL_EJECUCION.md`](MANUAL_EJECUCION.md).

El paso a paso completo está en [`MANUAL_EJECUCION.md`](MANUAL_EJECUCION.md).
