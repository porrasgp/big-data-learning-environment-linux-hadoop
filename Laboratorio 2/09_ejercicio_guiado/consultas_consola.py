#!/usr/bin/env python3
"""Imprime en consola consultas SQL sencillas sobre la base SQLite del ejercicio.

Uso:
    python3 consultas_consola.py
    python3 consultas_consola.py --listar
    python3 consultas_consola.py --id 3
    python3 consultas_consola.py --reto

Modo por defecto: para cada consulta imprime enunciado, SQL y resultados.
--listar muestra solo el catálogo sin conectarse a la base.
--reto muestra enunciado y pista, ejecuta tu SQL y compara con la respuesta
de referencia antes de revelarla.
"""

import argparse
import re
import sqlite3
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

CONSULTAS = [
    {
        "id": 1,
        "nivel": "básica",
        "titulo": "Ediciones por década",
        "enunciado": "Cuenta las ediciones de cada década, sin incluir las que no tienen década.",
        "pista": "Filtra con IS NOT NULL, agrupa por decada y ordena de más antigua a más reciente.",
        "sql": """SELECT decada, COUNT(*) AS ediciones
FROM edicion
WHERE decada IS NOT NULL
GROUP BY decada
ORDER BY decada""",
    },
    {
        "id": 2,
        "nivel": "básica",
        "titulo": "Los 10 idiomas más usados",
        "enunciado": "Muestra los 10 códigos de idioma con más ediciones.",
        "pista": "La tabla edicion_idioma ya resuelve la relación N:M; agrupa por codigo.",
        "sql": """SELECT codigo AS idioma, COUNT(*) AS ediciones
FROM edicion_idioma
GROUP BY codigo
ORDER BY ediciones DESC
LIMIT 10""",
    },
    {
        "id": 3,
        "nivel": "básica",
        "titulo": "Distribución de valoraciones",
        "enunciado": "Para cada nota (1 a 5), muestra cuántas valoraciones hay y qué porcentaje representa.",
        "pista": "SUM(COUNT(*)) OVER () calcula el total sin colapsar las filas del GROUP BY.",
        "sql": """SELECT valor,
       COUNT(*) AS valoraciones,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS porcentaje
FROM valoracion
GROUP BY valor
ORDER BY valor""",
    },
    {
        "id": 4,
        "nivel": "básica",
        "titulo": "Estados de lectura",
        "enunciado": "Cuenta los eventos de lectura por estado y las obras distintas en cada estado.",
        "pista": "COUNT(*) cuenta eventos; COUNT(DISTINCT clave_obra) cuenta obras únicas.",
        "sql": """SELECT estado,
       COUNT(*) AS eventos,
       COUNT(DISTINCT clave_obra) AS obras
FROM lectura
GROUP BY estado
ORDER BY eventos DESC""",
    },
    {
        "id": 5,
        "nivel": "básica",
        "titulo": "Editoriales con más ediciones",
        "enunciado": "Muestra las 10 editoriales con más ediciones.",
        "pista": "Une edicion_editorial con editorial por editorial_id.",
        "sql": """SELECT e.nombre AS editorial, COUNT(*) AS ediciones
FROM edicion_editorial ee
JOIN editorial e ON e.editorial_id = ee.editorial_id
GROUP BY e.nombre
ORDER BY ediciones DESC
LIMIT 10""",
    },
    {
        "id": 6,
        "nivel": "básica",
        "titulo": "Obras con título largo",
        "enunciado": "Muestra los 5 títulos más largos, solo si tienen más de 40 caracteres.",
        "pista": "length(titulo) sirve tanto en WHERE como en SELECT y ORDER BY.",
        "sql": """SELECT clave_obra, titulo, length(titulo) AS longitud
FROM obra
WHERE length(titulo) > 40
ORDER BY longitud DESC
LIMIT 5""",
    },
    {
        "id": 7,
        "nivel": "media",
        "titulo": "Autores con más obras",
        "enunciado": "Lista los 10 autores con más obras distintas.",
        "pista": "Necesitas la tabla intermedia obra_autor y contar DISTINCT clave_obra.",
        "sql": """SELECT a.nombre AS autor, COUNT(DISTINCT oa.clave_obra) AS obras
FROM autor a
JOIN obra_autor oa ON oa.clave_autor = a.clave_autor
GROUP BY a.clave_autor, a.nombre
ORDER BY obras DESC, autor
LIMIT 10""",
    },
    {
        "id": 8,
        "nivel": "media",
        "titulo": "Ediciones sin autor",
        "enunciado": "Cuenta cuántas ediciones no aparecen en edicion_autor.",
        "pista": "Un LEFT JOIN desde edicion hacia edicion_autor deja NULL la clave derecha.",
        "sql": """SELECT COUNT(*) AS ediciones_sin_autor
FROM edicion e
LEFT JOIN edicion_autor ea ON ea.clave_edicion = e.clave_edicion
WHERE ea.clave_edicion IS NULL""",
    },
    {
        "id": 9,
        "nivel": "media",
        "titulo": "Autores sin ediciones",
        "enunciado": "Muestra hasta 10 autores que no aparecen en ninguna edición.",
        "pista": "NOT EXISTS es más claro que NOT IN cuando la subconsulta puede devolver NULL.",
        "sql": """SELECT a.clave_autor, a.nombre
FROM autor a
WHERE NOT EXISTS (
    SELECT 1 FROM edicion_autor ea WHERE ea.clave_autor = a.clave_autor
)
ORDER BY a.nombre
LIMIT 10""",
    },
    {
        "id": 10,
        "nivel": "media",
        "titulo": "Ranking de obras valoradas",
        "enunciado": "Para obras con al menos 5 valoraciones, muestra media, puesto y cuartil.",
        "pista": "Primero agrega en un CTE; después aplica RANK() y NTILE(4) sobre la media.",
        "sql": """WITH medias AS (
    SELECT clave_obra, AVG(valor) AS media, COUNT(*) AS n
    FROM valoracion
    GROUP BY clave_obra
    HAVING COUNT(*) >= 5
)
SELECT o.titulo,
       m.n AS valoraciones,
       ROUND(m.media, 2) AS media,
       RANK() OVER (ORDER BY m.media DESC) AS puesto,
       NTILE(4) OVER (ORDER BY m.media DESC) AS cuartil
FROM medias m
JOIN obra o ON o.clave_obra = m.clave_obra
ORDER BY puesto
LIMIT 15""",
    },
]


def es_consulta_segura(sql):
    return bool(re.match(r"^\s*(SELECT|WITH)\b", sql, re.IGNORECASE))


def limitar(sql, limite):
    if not limite or re.search(r"\blimit\b", sql, re.IGNORECASE):
        return sql
    return sql.rstrip().rstrip(";") + f"\nLIMIT {limite}"


def ejecutar(conexion, sql, limite=50):
    if not es_consulta_segura(sql):
        raise ValueError("solo se permiten consultas SELECT o WITH")
    consulta = limitar(sql, limite)
    inicio = time.monotonic()

    def interrumpir():
        return 1 if time.monotonic() - inicio > 8 else 0

    conexion.set_progress_handler(interrumpir, 20000)
    try:
        cursor = conexion.execute(consulta)
        columnas = [descripcion[0] for descripcion in cursor.description]
        filas = cursor.fetchall()
    finally:
        conexion.set_progress_handler(None, 0)
    return columnas, filas, time.monotonic() - inicio


def formatear_tabla(columnas, filas, max_filas=50, ancho_max=58):
    if not columnas:
        print("(sin columnas)")
        return
    vistas = filas[:max_filas]
    anchos = []
    for indice, columna in enumerate(columnas):
        valores = [str(fila[indice]) if fila[indice] is not None else "NULL" for fila in vistas]
        ancho = max(len(columna), *(len(valor) for valor in valores)) if valores else len(columna)
        anchos.append(min(ancho, ancho_max))
    separador = "+" + "+".join("-" * (ancho + 2) for ancho in anchos) + "+"
    print(separador)

    def pintar(valores):
        celdas = []
        for valor, ancho in zip(valores, anchos):
            texto = str(valor) if valor is not None else "NULL"
            if len(texto) > ancho:
                texto = texto[: ancho - 3] + "..."
            celdas.append(f" {texto:<{ancho}} ")
        print("|" + "|".join(celdas) + "|")

    pintar(columnas)
    print(separador)
    for fila in vistas:
        pintar(fila)
    print(separador)
    if len(filas) > max_filas:
        print(f"(mostrando {max_filas} de {len(filas):,} filas)")
    elif not filas:
        print("(0 filas)")


def imprimir_consulta(consulta, conexion=None):
    print()
    print("=" * 72)
    print(f"[{consulta['id']:02d}] {consulta['titulo']} ({consulta['nivel']})")
    print("=" * 72)
    print(consulta["enunciado"])
    print("-" * 72)
    print(consulta["sql"])
    if conexion is None:
        return
    print("-" * 72)
    columnas, filas, segundos = ejecutar(conexion, consulta["sql"])
    formatear_tabla(columnas, filas)
    etiqueta = "fila" if len(filas) == 1 else "filas"
    print(f"{len(filas):,} {etiqueta} en {segundos * 1000:.1f} ms")


def modo_listar():
    for consulta in CONSULTAS:
        imprimir_consulta(consulta)


def modo_todas(conexion):
    for consulta in CONSULTAS:
        imprimir_consulta(consulta, conexion)


def modo_reto(conexion):
    retos = [consulta for consulta in CONSULTAS if consulta["nivel"] == "media"]
    resueltos = 0
    print("MODO RETO: escribe tu SQL. Se comparará con el resultado de referencia.")
    for consulta in retos:
        print()
        print("=" * 72)
        print(f"RETO {consulta['id']:02d} · {consulta['titulo']}")
        print("=" * 72)
        print(consulta["enunciado"])
        print(f"Pista: {consulta['pista']}")
        try:
            respuesta = input("Tu SQL (ENTER para ver la solución): ").strip()
        except EOFError:
            print("\nSin entrada interactiva: se muestra la solución.")
            respuesta = ""
        if not respuesta:
            print("Solución de referencia:")
            print(consulta["sql"])
            continue
        try:
            columnas, filas, _ = ejecutar(conexion, respuesta, limite=0)
            _, esperadas, _ = ejecutar(conexion, consulta["sql"], limite=0)
        except (sqlite3.Error, ValueError) as error:
            print(f"FAIL: {error}")
            print("Solución de referencia:")
            print(consulta["sql"])
            continue
        acierto = sorted(map(repr, filas)) == sorted(map(repr, esperadas))
        if acierto:
            resueltos += 1
            print("OK: tu resultado coincide con la referencia.")
        else:
            print(f"FAIL: esperadas {len(esperadas):,} filas, obtuviste {len(filas):,}.")
        formatear_tabla(columnas, filas, max_filas=10)
        print("Solución de referencia:")
        print(consulta["sql"])
    print()
    print(f"Retos resueltos: {resueltos}/{len(retos)}")
    print("Guarda esta salida de consola como evidencia para la rúbrica.")


def abrir_base(ruta):
    if not ruta.exists():
        print(f"ERROR: no existe {ruta}")
        print("Primero ejecuta: python3 consumir_datos.py --guiado")
        return None
    conexion = sqlite3.connect(f"file:{ruta}?mode=ro", uri=True)
    conexion.execute("PRAGMA query_only = ON")
    return conexion


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", default=str(RAIZ / "data" / "ejercicio.sqlite"), help="ruta de la base SQLite")
    ap.add_argument("--listar", action="store_true", help="imprimir solo el SQL, sin resultados")
    ap.add_argument("--id", type=int, help="ejecutar solo una consulta por su número")
    ap.add_argument("--reto", action="store_true", help="modo interactivo con pistas y comprobación")
    args = ap.parse_args()

    if args.listar:
        modo_listar()
        return 0
    if args.id is not None and args.id not in [consulta["id"] for consulta in CONSULTAS]:
        print(f"ERROR: no existe la consulta {args.id}. Usa --listar para ver el catálogo.")
        return 1

    conexion = abrir_base(Path(args.db).resolve())
    if conexion is None:
        return 1
    try:
        if args.reto:
            modo_reto(conexion)
        elif args.id is not None:
            consulta = next(item for item in CONSULTAS if item["id"] == args.id)
            imprimir_consulta(consulta, conexion)
        else:
            modo_todas(conexion)
    finally:
        conexion.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
