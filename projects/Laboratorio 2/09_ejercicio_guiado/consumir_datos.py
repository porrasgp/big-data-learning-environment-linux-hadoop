#!/usr/bin/env python3
"""Consume los CSV curados de Open Library y construye una base SQLite.

Uso:
    python3 consumir_datos.py --guiado
    python3 consumir_datos.py --reiniciar
    python3 consumir_datos.py --csv RUTA --db RUTA

Entrada:  ../data/export/<tabla>/part-*.csv  (13 tablas, sin cabecera)
Salida:   ../data/ejercicio.sqlite

El orden de carga y las columnas se toman de 05_carga_postgres/tablas.py.
Si ese archivo no está disponible, se usa una copia incorporada idéntica.

Las fechas se guardan como TEXT: en Open Library hay fechas históricas
irregulares ("June 26, 1992") y las fechas ISO ordenan bien como texto.
Un campo vacío del CSV se carga como NULL.
"""

import argparse
import csv
import sqlite3
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

TABLAS_FALLBACK = {
    "obra": ["clave_obra", "titulo", "subtitulo", "anio_primera_publicacion", "num_portadas", "descripcion"],
    "autor": ["clave_autor", "nombre", "nombre_personal", "fecha_nacimiento", "fecha_muerte"],
    "editorial": ["editorial_id", "nombre"],
    "idioma": ["codigo"],
    "tema": ["tema_id", "nombre"],
    "edicion": [
        "clave_edicion", "clave_obra", "titulo", "subtitulo", "fecha_publicacion",
        "anio_publicacion", "decada", "paginas", "formato_fisico", "num_portadas",
        "isbn_10", "isbn_13",
    ],
    "obra_autor": ["clave_obra", "clave_autor"],
    "edicion_autor": ["clave_edicion", "clave_autor"],
    "edicion_editorial": ["clave_edicion", "editorial_id"],
    "edicion_idioma": ["clave_edicion", "codigo"],
    "obra_tema": ["clave_obra", "tema_id"],
    "valoracion": ["clave_obra", "clave_edicion", "valor", "fecha"],
    "lectura": ["clave_obra", "clave_edicion", "estado", "fecha"],
}

TIPO_COLUMNA = {
    "clave_obra": "TEXT", "clave_edicion": "TEXT", "clave_autor": "TEXT",
    "codigo": "TEXT", "titulo": "TEXT", "subtitulo": "TEXT", "descripcion": "TEXT",
    "nombre": "TEXT", "nombre_personal": "TEXT", "fecha_nacimiento": "TEXT",
    "fecha_muerte": "TEXT", "fecha_publicacion": "TEXT", "formato_fisico": "TEXT",
    "isbn_10": "TEXT", "isbn_13": "TEXT", "estado": "TEXT", "fecha": "TEXT",
    "editorial_id": "INTEGER", "tema_id": "INTEGER", "num_portadas": "INTEGER",
    "anio_primera_publicacion": "INTEGER", "anio_publicacion": "INTEGER",
    "decada": "INTEGER", "paginas": "INTEGER", "valor": "INTEGER",
}

PRIMARY_KEYS = {
    "obra": ["clave_obra"],
    "autor": ["clave_autor"],
    "editorial": ["editorial_id"],
    "idioma": ["codigo"],
    "tema": ["tema_id"],
    "edicion": ["clave_edicion"],
    "obra_autor": ["clave_obra", "clave_autor"],
    "edicion_autor": ["clave_edicion", "clave_autor"],
    "edicion_editorial": ["clave_edicion", "editorial_id"],
    "edicion_idioma": ["clave_edicion", "codigo"],
    "obra_tema": ["clave_obra", "tema_id"],
}

FOREIGN_KEYS = {
    "edicion": [("clave_obra", "obra", "clave_obra")],
    "obra_autor": [("clave_obra", "obra", "clave_obra"), ("clave_autor", "autor", "clave_autor")],
    "edicion_autor": [("clave_edicion", "edicion", "clave_edicion"), ("clave_autor", "autor", "clave_autor")],
    "edicion_editorial": [("clave_edicion", "edicion", "clave_edicion"), ("editorial_id", "editorial", "editorial_id")],
    "edicion_idioma": [("clave_edicion", "edicion", "clave_edicion"), ("codigo", "idioma", "codigo")],
    "obra_tema": [("clave_obra", "obra", "clave_obra"), ("tema_id", "tema", "tema_id")],
    "valoracion": [("clave_obra", "obra", "clave_obra"), ("clave_edicion", "edicion", "clave_edicion")],
    "lectura": [("clave_obra", "obra", "clave_obra"), ("clave_edicion", "edicion", "clave_edicion")],
}

REQUERIDAS = {
    ("obra", "clave_obra"), ("obra", "titulo"), ("obra", "num_portadas"),
    ("autor", "clave_autor"), ("autor", "nombre"),
    ("editorial", "editorial_id"), ("editorial", "nombre"),
    ("idioma", "codigo"), ("tema", "tema_id"), ("tema", "nombre"),
    ("edicion", "clave_edicion"), ("edicion", "titulo"), ("edicion", "num_portadas"),
    ("valoracion", "clave_obra"), ("valoracion", "valor"), ("valoracion", "fecha"),
    ("lectura", "clave_obra"), ("lectura", "estado"), ("lectura", "fecha"),
}
for _tabla, _columnas in PRIMARY_KEYS.items():
    for _columna in _columnas:
        REQUERIDAS.add((_tabla, _columna))
OPCIONALES = {
    ("edicion", "clave_obra"),
    ("valoracion", "clave_edicion"),
    ("lectura", "clave_edicion"),
}
for _tabla, _claves in FOREIGN_KEYS.items():
    for _columna, _ref_tabla, _ref_columna in _claves:
        if (_tabla, _columna) not in OPCIONALES:
            REQUERIDAS.add((_tabla, _columna))

RESTRICCIONES = {
    ("obra", "anio_primera_publicacion"): "BETWEEN 1450 AND 2100",
    ("obra", "num_portadas"): ">= 0",
    ("edicion", "anio_publicacion"): "BETWEEN 1450 AND 2100",
    ("edicion", "paginas"): "> 0",
    ("edicion", "num_portadas"): ">= 0",
    ("valoracion", "valor"): "BETWEEN 1 AND 5",
}

UNICAS = {"editorial": ["nombre"], "tema": ["nombre"]}

PREGUNTAS = [
    (
        "Claves naturales y sustitutas",
        "¿Por qué clave_obra es TEXT pero editorial_id es INTEGER? "
        "Mira 04_modelado/ddl_normalizado.sql y 04_modelado/diagrama_er.md.",
    ),
    (
        "Hechos sin clave primaria",
        "¿Por qué valoracion y lectura no tienen PRIMARY KEY? "
        "Mira el comentario del DDL y 04_modelado/README.md.",
    ),
    (
        "Fechas como texto",
        "¿Por qué fecha_nacimiento y fecha_publicacion son TEXT? "
        "Compara varias filas de data/export/autor y data/export/edicion.",
    ),
    (
        "Nulos y cadenas vacías",
        "¿Cómo distingue exportar_csv.py un NULL de una cadena vacía y cómo los trata este script? "
        "Mira 05_carga_postgres/exportar_csv.py.",
    ),
]


def cargar_tablas():
    ruta = RAIZ / "05_carga_postgres" / "tablas.py"
    if ruta.exists():
        try:
            sys.path.insert(0, str(ruta.parent))
            from tablas import TABLAS
            return TABLAS, f"importada desde {ruta.relative_to(RAIZ)}"
        except Exception as error:
            print(f"Aviso: no se pudo importar tablas.py ({error}). Se usa la copia incorporada.")
        finally:
            if sys.path and sys.path[0] == str(ruta.parent):
                sys.path.pop(0)
    return TABLAS_FALLBACK, "copia incorporada"


def tipo_de(columna):
    return TIPO_COLUMNA.get(columna, "TEXT")


def crear_esquema(conexion, tablas):
    conexion.execute("PRAGMA foreign_keys = ON")
    for tabla, columnas in tablas.items():
        definiciones = []
        for columna in columnas:
            partes = [f'"{columna}"', tipo_de(columna)]
            if (tabla, columna) in REQUERIDAS:
                partes.append("NOT NULL")
            regla = RESTRICCIONES.get((tabla, columna))
            if regla:
                partes.append(f'CHECK ("{columna}" {regla})')
            definiciones.append(" ".join(partes))
        if tabla in PRIMARY_KEYS:
            claves = ", ".join(f'"{c}"' for c in PRIMARY_KEYS[tabla])
            definiciones.append(f"PRIMARY KEY ({claves})")
        for columna, tabla_ref, columna_ref in FOREIGN_KEYS.get(tabla, []):
            definiciones.append(
                f'FOREIGN KEY ("{columna}") REFERENCES "{tabla_ref}" ("{columna_ref}")'
            )
        for columna in UNICAS.get(tabla, []):
            definiciones.append(f'UNIQUE ("{columna}")')
        conexion.execute(f'CREATE TABLE "{tabla}" (' + ", ".join(definiciones) + ")")


def leer_filas(tabla, columnas, carpeta_csv):
    ruta = Path(carpeta_csv)
    archivos = sorted(ruta.glob("part-*.csv")) if ruta.is_dir() else [ruta]
    archivos = [archivo for archivo in archivos if archivo.is_file()]
    filas = []
    descartadas = 0
    for archivo in archivos:
        with archivo.open("r", encoding="utf-8", newline="") as manejador:
            lector = csv.reader(manejador, delimiter=",", quotechar='"', doublequote=True, strict=True)
            for registro in lector:
                if len(registro) != len(columnas):
                    descartadas += 1
                    continue
                fila = []
                valida = True
                for columna, valor in zip(columnas, registro):
                    if valor == "":
                        convertido = None
                    elif tipo_de(columna) == "INTEGER":
                        try:
                            convertido = int(valor)
                        except ValueError:
                            convertido = None
                            valida = valida and (tabla, columna) not in REQUERIDAS
                    else:
                        convertido = valor
                    if convertido is None and (tabla, columna) in REQUERIDAS:
                        valida = False
                    fila.append(convertido)
                if valida:
                    filas.append(tuple(fila))
                else:
                    descartadas += 1
    return filas, descartadas


def crear_indices(conexion):
    creados = 0
    for tabla, claves in FOREIGN_KEYS.items():
        vistas = set()
        for columna, _tabla_ref, _columna_ref in claves:
            if columna in vistas:
                continue
            vistas.add(columna)
            conexion.execute(
                f'CREATE INDEX "idx_{tabla}_{columna}" ON "{tabla}" ("{columna}")'
            )
            creados += 1
    return creados


def imprimir_guiado():
    print()
    print("=" * 72)
    print("PREGUNTAS PARA INVESTIGAR (escribe tus respuestas en tu cuaderno)")
    print("=" * 72)
    for numero, (titulo, pista) in enumerate(PREGUNTAS, 1):
        print(f"{numero}. {titulo}")
        print(f"   Dónde mirar: {pista}")
    print("Después ejecuta: python3 consultas_consola.py --reto")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--csv", default=str(RAIZ / "data" / "export"), help="carpeta con las 13 carpetas de part-*.csv")
    ap.add_argument("--db", default=str(RAIZ / "data" / "ejercicio.sqlite"), help="archivo SQLite de salida")
    ap.add_argument("--guiado", action="store_true", help="imprime las preguntas de investigación")
    ap.add_argument("--reiniciar", action="store_true", help="borra la base si ya existe")
    args = ap.parse_args()

    ruta_db = Path(args.db).resolve()
    ruta_csv = Path(args.csv).resolve()
    if not ruta_csv.exists():
        print(f"ERROR: no existe la carpeta de CSV: {ruta_csv}")
        return 1
    if ruta_db.exists():
        if not args.reiniciar:
            print(f"ERROR: ya existe {ruta_db}. Usa --reiniciar para volver a crearla.")
            return 1
        ruta_db.unlink()
    ruta_db.parent.mkdir(parents=True, exist_ok=True)

    tablas, origen = cargar_tablas()
    inicio = time.monotonic()
    conteos = {}
    descartes = {}

    conexion = sqlite3.connect(ruta_db)
    try:
        crear_esquema(conexion, tablas)
        for tabla, columnas in tablas.items():
            filas, malas = leer_filas(tabla, columnas, ruta_csv / tabla)
            if not filas:
                print(f"ERROR: no hay filas válidas para {tabla} en {ruta_csv / tabla}")
                return 1
            marcadores = ", ".join("?" for _ in columnas)
            nombres = ", ".join(f'"{c}"' for c in columnas)
            try:
                conexion.executemany(
                    f'INSERT INTO "{tabla}" ({nombres}) VALUES ({marcadores})', filas
                )
            except sqlite3.IntegrityError as error:
                print(f"ERROR al cargar {tabla}: {error}")
                return 1
            conteos[tabla] = len(filas)
            descartes[tabla] = malas
            print(f">> {tabla:<18} {len(filas):>9,} filas cargadas", flush=True)

        indices = crear_indices(conexion)
        conexion.execute("ANALYZE")
        conexion.commit()
        problemas = conexion.execute("PRAGMA foreign_key_check").fetchall()
    finally:
        conexion.close()

    print()
    print(f"{'TABLA':<20} {'FILAS':>10} {'DESCARTADAS':>12}")
    print("-" * 44)
    for tabla, total in conteos.items():
        print(f"{tabla:<20} {total:>10,} {descartes[tabla]:>12,}")
    print("-" * 44)
    print(f"{'TOTAL':<20} {sum(conteos.values()):>10,} {sum(descartes.values()):>12,}")
    print(f"Definición de tablas: {origen}")
    print(f"Índices creados: {indices}")
    print(f"Claves foráneas rotas: {len(problemas)}")
    print(f"Base: {ruta_db}")
    print(f"Tiempo: {time.monotonic() - inicio:.1f} s")

    if problemas:
        print("Ejemplos de claves rotas:")
        for fila in problemas[:5]:
            print("  ", fila)
        return 1

    if args.guiado:
        imprimir_guiado()
    return 0


if __name__ == "__main__":
    sys.exit(main())
