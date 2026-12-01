# Manual de ejecución manual — Laboratorio 2

Ejercicio de SQL sobre SQLite. El laboratorio incluye el cargador, el catálogo de
consultas y la rúbrica; los CSV de origen se colocan en `data/export/`.

## 1. Requisitos

- Python 3.9 o superior. `sqlite3` viene incluido en la biblioteca estándar.
- No hace falta instalar paquetes con `pip`.

Todos los comandos parten de la carpeta del laboratorio:

```bash
cd "Laboratorio 2"
```

## 2. Contenido actual

| Archivo | Función |
|---|---|
| `09_ejercicio_guiado/consumir_datos.py` | Crea `data/ejercicio.sqlite` desde los CSV curados |
| `09_ejercicio_guiado/consultas_consola.py` | Ejecuta y explica 10 consultas SQL |
| `rubrica.md` | Criterios de evaluación del proyecto final |

## 3. Preparar los datos

`consumir_datos.py` lee esta estructura:

```text
Laboratorio 2/
└── data/
    └── export/
        ├── obra/part-*.csv
        ├── autor/part-*.csv
        ├── editorial/part-*.csv
        ├── idioma/part-*.csv
        ├── tema/part-*.csv
        ├── edicion/part-*.csv
        ├── obra_autor/part-*.csv
        ├── edicion_autor/part-*.csv
        ├── edicion_editorial/part-*.csv
        ├── edicion_idioma/part-*.csv
        ├── obra_tema/part-*.csv
        ├── valoracion/part-*.csv
        └── lectura/part-*.csv
```

Los CSV no vienen incluidos en esta carpeta. Si tienes el paquete completo del
laboratorio, copia las 13 carpetas dentro de `data/export/`. Si no, pide los
datos al docente antes de continuar.

También puedes usar otra ubicación:

```bash
python3 09_ejercicio_guiado/consumir_datos.py \
  --csv /ruta/a/export \
  --db /ruta/a/ejercicio.sqlite \
  --reiniciar
```

## 4. Crear la base SQLite

```bash
python3 09_ejercicio_guiado/consumir_datos.py --guiado --reiniciar
```

Qué hace:

1. Crea las 13 tablas con claves primarias, claves foráneas y `CHECK`.
2. Carga los `part-*.csv` sin cabecera.
3. Convierte cadenas vacías en `NULL`.
4. Descarta filas con columnas obligatorias vacías.
5. Crea índices para las claves foráneas y ejecuta `ANALYZE`.
6. Comprueba `PRAGMA foreign_key_check`.
7. Si usas `--guiado`, imprime preguntas de investigación.

Salida esperada: una tabla por cada tabla cargada, el total de filas, las filas
descartadas, los índices creados y `Claves foráneas rotas: 0`.

La base se guarda por defecto en `data/ejercicio.sqlite`.

## 5. Ejecutar las consultas

```bash
# Todas las consultas con resultados
python3 09_ejercicio_guiado/consultas_consola.py

# Solo el catálogo, sin conectarse a la base
python3 09_ejercicio_guiado/consultas_consola.py --listar

# Una consulta concreta
python3 09_ejercicio_guiado/consultas_consola.py --id 3

# Modo reto: escribes tu SQL y se compara con la referencia
python3 09_ejercicio_guiado/consultas_consola.py --reto
```

La base se abre en modo solo lectura (`mode=ro` y `PRAGMA query_only`). Solo se
permiten consultas que empiecen por `SELECT` o `WITH`.

## 6. Consultas incluidas

| N.º | Tema | Nivel |
|---:|---|---|
| 1 | Ediciones por década | básica |
| 2 | Idiomas más usados | básica |
| 3 | Distribución de valoraciones | básica |
| 4 | Estados de lectura | básica |
| 5 | Editoriales con más ediciones | básica |
| 6 | Obras con título largo | básica |
| 7 | Autores con más obras | media |
| 8 | Ediciones sin autor | media |
| 9 | Autores sin ediciones | media |
| 10 | Ranking de obras valoradas | media |

El modo `--reto` usa solo las consultas de nivel medio.

## 7. Repetir desde cero

```bash
rm -f data/ejercicio.sqlite
python3 09_ejercicio_guiado/consumir_datos.py --reiniciar
```

`--reiniciar` borra la base existente antes de crearla.

## 8. Problemas frecuentes

| Síntoma | Causa probable | Solución |
|---|---|---|
| `ERROR: no existe la carpeta de CSV` | Falta `data/export/` | Copia las 13 carpetas de `part-*.csv` |
| `ERROR: ya existe ...ejercicio.sqlite` | La base ya se creó | Añade `--reiniciar` |
| `no existe ...ejercicio.sqlite` al consultar | No se ejecutó el cargador | Ejecuta `consumir_datos.py` primero |
| `Claves foráneas rotas` distinto de 0 | CSV incompletos o desordenados | Revisa las carpetas y vuelve a cargar |
| `solo se permiten consultas SELECT o WITH` | Intentaste un `INSERT`/`DROP` | Usa solo consultas de lectura |

## 9. Rúbrica

El archivo `rubrica.md` describe la entrega del proyecto final: ingesta, limpieza,
modelo, carga, consultas, optimización, informe y presentación. Úsalo como lista
de comprobación antes de entregar.
