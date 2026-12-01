# `dump/` — dumps de Open Library

Esta carpeta contiene los **dumps TSV de Open Library** que alimentan el
pipeline. Los archivos incluidos son un subconjunto pequeño y coherente del
snapshot del curso: no hace falta descargar los dumps completos para ejecutar
el proyecto.

| Archivo | Filas aprox. | Tamaño |
|---|---:|---:|
| `raw/authors.tsv.gz` | 381 | 134 KB |
| `raw/works.tsv.gz` | 200 | 230 KB |
| `raw/editions.tsv.gz` | ~1.500 | 337 KB |
| `raw/ratings.tsv.gz` | ~47.000 | 209 KB |
| `raw/reading-log.tsv.gz` | ~1.160.000 | 4,2 MB |

Licencia de los datos: **CC0 1.0** (dominio público). Fuente:
<https://openlibrary.org/developers/dumps>.

## Formato

Los archivos son TSV sin cabecera y comprimidos con gzip. Hay dos formatos:

**editions, works, authors** (5 columnas):

```text
type <TAB> key <TAB> revision <TAB> last_modified <TAB> JSON
```

**ratings** y **reading-log** (4 columnas):

```text
/works/OL1629179W <TAB> /books/OL22981670M <TAB> 5 <TAB> 2018-06-20
/works/OL3910802W <TAB> \N <TAB> Already Read <TAB> 2026-08-28
```

`\N` significa nulo (por ejemplo, la edición no está asociada).

## Conversión a CSV

El conversor usa solo la biblioteca estándar, lee en streaming y escribe los
CSV directamente en `data/`:

```bash
python3 dump/convertir_a_csv.py                 # todos los dumps de dump/raw/
python3 dump/convertir_a_csv.py --limite 100    # solo unas filas, para probar
```

Genera:

| CSV | Columnas |
|---|---|
| `data/editions.csv` | clave, revision, ultima_modificacion, titulo, subtitulo, fecha_publicacion, editoriales, isbn_10, isbn_13, paginas, formato_fisico, idiomas, autores_claves, obras_claves, temas, num_portadas |
| `data/works.csv` | clave, revision, ultima_modificacion, titulo, subtitulo, fecha_primera_publicacion, autores_claves, temas, num_portadas, descripcion |
| `data/authors.csv` | clave, revision, ultima_modificacion, nombre, nombre_personal, fecha_nacimiento, fecha_muerte, nombres_alternativos |
| `data/ratings.csv` | obra_clave, edicion_clave, valoracion, fecha |
| `data/reading-log.csv` | obra_clave, edicion_clave, estado, fecha |

`ejecutar_todo.sh` ejecuta esta conversión automáticamente si faltan los CSV
en `data/`.

## Dumps completos (opcional)

Si quieres trabajar con el snapshot completo, descarga los archivos desde
Open Library y colócalos en `dump/raw/` con su nombre original, por ejemplo
`ol_dump_works_2026-10-31.txt.gz`. El conversor los detecta por el nombre y
genera los mismos CSV. Ten en cuenta que el snapshot completo ocupa unos
17,6 GB comprimidos y la conversión de `editions` (12,6 GB) puede tardar
bastante. Los dumps completos no se versionan: `.gitignore` ignora
`dump/raw/*.txt.gz`.
