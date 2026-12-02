"""Genera docs/manual-docente.pdf, guía de laboratorio del pipeline Pokémon Streaming."""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    HRFlowable,
    KeepTogether,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Preformatted,
    Spacer,
    Table,
    TableStyle,
)

OUT = Path(__file__).resolve().parent.parent / "docs" / "manual-docente.pdf"

NAVY = colors.HexColor("#102A43")
TEAL = colors.HexColor("#0E7490")
AMBER = colors.HexColor("#D97706")
INK = colors.HexColor("#243B53")
MUTED = colors.HexColor("#627D98")
LINE = colors.HexColor("#D9E2EC")
PALE = colors.HexColor("#F0F4F8")
PALE_TEAL = colors.HexColor("#E6F5F7")
PALE_AMBER = colors.HexColor("#FFF5E6")
CODE_BG = colors.HexColor("#0F172A")
CODE_FG = colors.HexColor("#E2E8F0")
WHITE = colors.white

W = A4[0] - 4 * cm

S = {
    "kicker": ParagraphStyle("kicker", fontName="Helvetica-Bold", fontSize=9, leading=12,
                             textColor=TEAL),
    "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=27, leading=31,
                            textColor=NAVY),
    "subtitle": ParagraphStyle("subtitle", fontName="Helvetica", fontSize=14, leading=19,
                               textColor=TEAL),
    "cover_text": ParagraphStyle("cover_text", fontName="Helvetica", fontSize=10, leading=15,
                                 textColor=INK, alignment=TA_JUSTIFY),
    "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=14, leading=17,
                         textColor=WHITE),
    "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=10.5, leading=14,
                         textColor=NAVY, spaceBefore=9, spaceAfter=3),
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=9.3, leading=13.4,
                           textColor=INK, alignment=TA_JUSTIFY, spaceAfter=5),
    "bullet": ParagraphStyle("bullet", fontName="Helvetica", fontSize=9.2, leading=13,
                             textColor=INK),
    "small": ParagraphStyle("small", fontName="Helvetica", fontSize=7.8, leading=10.5,
                            textColor=MUTED),
    "note": ParagraphStyle("note", fontName="Helvetica", fontSize=8.6, leading=12.2,
                           textColor=INK),
    "code": ParagraphStyle("code", fontName="Courier", fontSize=7.4, leading=10.2,
                           textColor=CODE_FG),
    "th": ParagraphStyle("th", fontName="Helvetica-Bold", fontSize=8.2, leading=11,
                         textColor=WHITE),
    "td": ParagraphStyle("td", fontName="Helvetica", fontSize=8.2, leading=11.2,
                         textColor=INK),
    "num": ParagraphStyle("num", fontName="Helvetica-Bold", fontSize=13, leading=16,
                          textColor=WHITE, alignment=TA_CENTER),
    "box_title": ParagraphStyle("box_title", fontName="Helvetica-Bold", fontSize=9.5,
                                leading=12, textColor=WHITE, alignment=TA_CENTER),
    "box_sub": ParagraphStyle("box_sub", fontName="Helvetica", fontSize=7.4, leading=10,
                              textColor=WHITE, alignment=TA_CENTER),
    "arrow": ParagraphStyle("arrow", fontName="Helvetica-Bold", fontSize=17, leading=20,
                            textColor=TEAL, alignment=TA_CENTER),
    "meta_k": ParagraphStyle("meta_k", fontName="Helvetica-Bold", fontSize=8.6, leading=11,
                             textColor=TEAL),
    "meta_v": ParagraphStyle("meta_v", fontName="Helvetica", fontSize=8.6, leading=11,
                             textColor=INK),
}


def section(number, title):
    t = Table([[Paragraph(str(number), S["num"]), Paragraph(title, S["h1"])]],
              colWidths=[1.15 * cm, W - 1.15 * cm], rowHeights=[1.02 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), TEAL),
        ("BACKGROUND", (1, 0), (1, 0), NAVY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (0, 0), 0),
        ("LEFTPADDING", (1, 0), (1, 0), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return KeepTogether([Spacer(1, 12), t, Spacer(1, 7)])


def h2(text):
    return Paragraph(text, S["h2"])


def body(text):
    return Paragraph(text, S["body"])


def code(text):
    t = Table([[Preformatted(text.strip("\n"), S["code"])]], colWidths=[W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CODE_BG),
        ("LINEBEFORE", (0, 0), (0, -1), 3, TEAL),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    return t


def callout(label, text, tone="teal"):
    accent, bg = (TEAL, PALE_TEAL) if tone == "teal" else (AMBER, PALE_AMBER)
    label_color = "#0E7490" if tone == "teal" else "#B45309"
    inner = Paragraph(f'<b><font color="{label_color}">{label}</font></b>  {text}', S["note"])
    t = Table([[inner]], colWidths=[W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 3, accent),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return t


def data_table(headers, rows, widths):
    data = [[Paragraph(f"<b>{h}</b>", S["th"]) for h in headers]]
    data += [[Paragraph(str(c), S["td"]) for c in row] for row in rows]
    t = Table(data, colWidths=widths, repeatRows=1)
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.4, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            style.append(("BACKGROUND", (0, i), (-1, i), PALE))
    t.setStyle(TableStyle(style))
    return t


def numbered(items):
    rows = []
    for i, text in enumerate(items, 1):
        cell = Table([[Paragraph(str(i), S["num"])]], colWidths=[0.75 * cm], rowHeights=[0.75 * cm])
        cell.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), TEAL),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))
        rows.append([cell, Paragraph(text, S["bullet"])])
    t = Table(rows, colWidths=[0.9 * cm, W - 0.9 * cm])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (0, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def box(title, subtitle, bg):
    inner = Table([[Paragraph(title, S["box_title"])], [Paragraph(subtitle, S["box_sub"])]],
                  colWidths=[5.3 * cm])
    inner.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("TOPPADDING", (0, 0), (-1, 0), 8),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 2),
        ("BOTTOMPADDING", (0, 1), (-1, 1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    return inner


def architecture():
    flow = Table([[
        box("PRODUCTOR", "1 batalla / 2 s", NAVY),
        Paragraph("->", S["arrow"]),
        box("KAFKA + ZOOKEEPER", "pokemon.battles · 3 particiones", TEAL),
        Paragraph("->", S["arrow"]),
        box("SPARK STREAMING", "3 consultas · micro-lotes 10 s", NAVY),
    ]], colWidths=[5.3 * cm, 1.1 * cm, 5.3 * cm, 1.1 * cm, 5.3 * cm])
    flow.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    return flow


def on_page(canvas, doc):
    canvas.saveState()
    if doc.page > 1:
        canvas.setFont("Helvetica", 7.2)
        canvas.setFillColor(MUTED)
        canvas.drawString(2 * cm, A4[1] - 1.15 * cm, "GUÍA DE LABORATORIO  ·  POKÉMON STREAMING")
        canvas.drawRightString(A4[0] - 2 * cm, A4[1] - 1.15 * cm, "KAFKA · ZOOKEEPER · SPARK")
        canvas.setStrokeColor(LINE)
        canvas.setLineWidth(0.5)
        canvas.line(2 * cm, A4[1] - 1.38 * cm, A4[0] - 2 * cm, A4[1] - 1.38 * cm)
    canvas.setFont("Helvetica", 7.2)
    canvas.setFillColor(MUTED)
    canvas.drawString(2 * cm, 1.05 * cm, "Material didáctico · Uso en clase · v1.0")
    canvas.drawRightString(A4[0] - 2 * cm, 1.05 * cm, f"Página {doc.page}")
    canvas.restoreState()


def build():
    doc = BaseDocTemplate(
        str(OUT), pagesize=A4,
        leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.9 * cm, bottomMargin=1.7 * cm,
        title="Guía de laboratorio · Pokémon Streaming",
        author="Material didáctico",
        subject="Ejecución manual de Kafka + ZooKeeper + Spark Structured Streaming",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="main")
    doc.addPageTemplates([
        PageTemplate(id="cover", frames=[frame], onPage=on_page),
        PageTemplate(id="content", frames=[frame], onPage=on_page),
    ])

    st = []

    band = Table([[Paragraph("LABORATORIO DE STREAMING DE DATOS  ·  GUÍA DOCENTE", S["kicker"])]],
                 colWidths=[W])
    band.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PALE_TEAL),
        ("LINEBEFORE", (0, 0), (0, -1), 4, TEAL),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    st += [Spacer(1, 1.6 * cm), band, Spacer(1, 1.1 * cm)]
    st += [Paragraph("Batallas Pokémon<br/>en tiempo real", S["title"]), Spacer(1, 6)]
    st += [Paragraph("Kafka + ZooKeeper + Spark Structured Streaming", S["subtitle"])]
    st += [Spacer(1, 8), HRFlowable(width="100%", thickness=1.2, color=LINE), Spacer(1, 14)]
    st += [Paragraph(
        "Manual de ejecución manual y guía didáctica para el aula. Cada paso explica qué hace y "
        "cómo comprobarlo antes de continuar, para que el estudiante construya el pipeline con "
        "criterio y no solo copie comandos.", S["cover_text"])]
    st += [Spacer(1, 1.1 * cm)]
    meta = [
        ("Versión", "1.0  ·  Noviembre 2026"),
        ("Duración estimada", "60–75 minutos"),
        ("Nivel", "Intermedio · Procesamiento de flujos"),
        ("Prerrequisitos", "Podman, Python 3.12, ~4 GB de RAM libres"),
        ("Resultado", "3 consultas Spark activas + topic pokemon.alerts"),
    ]
    mt = Table([[Paragraph(k, S["meta_k"]), Paragraph(v, S["meta_v"])] for k, v in meta],
               colWidths=[4.2 * cm, W - 4.2 * cm])
    mt.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), PALE),
        ("GRID", (0, 0), (-1, -1), 0.4, LINE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    st += [mt, Spacer(1, 1.1 * cm)]
    st += [Paragraph(
        "Contenido: ficha de la sesión, arquitectura, preparación, arranque manual en 8 pasos, "
        "salida esperada, inspección de topics, modo sin contenedores, resolución de problemas, "
        "actividades y hoja de referencia rápida.", S["small"])]
    st += [NextPageTemplate("content"), PageBreak()]

    st += [section("1", "Ficha de la sesión")]
    st += [data_table(
        ["Campo", "Contenido"],
        [
            ("Objetivo general", "Comprender y operar un pipeline de streaming en tiempo real, desde la generación del evento hasta la agregación y las alertas."),
            ("Competencias", "Arrancar servicios, interpretar ventanas temporales, verificar offsets y diagnosticar fallos de arranque."),
            ("Material", "Repositorio pokemon-streaming, dataset de 1025 Pokémon, Podman con Compose y el entorno virtual .venv."),
            ("Dinámica sugerida", "El docente ejecuta los pasos 0–3; los estudiantes continúan en parejas y validan cada comprobación."),
            ("Evaluación", "Entregable de la actividad 5: captura de una ventana completa (10 batallas) y explicación del watermark."),
        ],
        [3.6 * cm, W - 3.6 * cm])]
    st += [Spacer(1, 10), h2("Objetivos de aprendizaje")]
    st += [numbered([
        "Identificar el rol de ZooKeeper, Kafka y Spark dentro del pipeline.",
        "Arrancar el clúster manualmente y comprobar la salud de cada servicio.",
        "Distinguir event time de processing time y explicar el watermark.",
        "Leer los topics con un consumidor y reconocer un mensaje de alerta.",
        "Cambiar un parámetro (intervalo o trigger) y observar su efecto en las ventanas.",
    ])]
    st += [Spacer(1, 10), h2("Conceptos que se ponen en práctica")]
    st += [data_table(
        ["Concepto", "Dónde aparece", "Qué observar"],
        [
            ("Micro-lote", "trigger(processingTime='10 seconds')", "Spark imprime un 'Batch' cada 10 s, no un mensaje por evento."),
            ("Event time", "Campo event_time del JSON", "La ventana se calcula con la hora del combate, no con la de llegada."),
            ("Watermark", "withWatermark(..., '10 seconds')", "Las ventanas viejas se cierran; el estado no crece sin límite."),
            ("Clave y partición", "key = winner_type", "Mismos tipos ganadores caen en la misma partición y conservan orden."),
            ("Checkpoint", "Volumen compartido /checkpoints", "Al reiniciar el job continúa desde el offset guardado."),
            ("Modos de salida", "update / complete", "Ventanas solo filas cambiadas; ranking reimprime la tabla completa."),
        ],
        [3.1 * cm, 6.0 * cm, W - 9.1 * cm])]

    st += [section("2", "Arquitectura del laboratorio")]
    st += [body(
        "El productor simula un combate por turnos cada dos segundos y publica el resultado como "
        "JSON en el topic <b>pokemon.battles</b>. Kafka, coordinado por ZooKeeper, reparte los "
        "mensajes en tres particiones. Spark Structured Streaming lee ese flujo y ejecuta tres "
        "consultas en paralelo: ventanas deslizantes, ranking histórico y alertas.")]
    st += [Spacer(1, 8), architecture(), Spacer(1, 8)]
    st += [callout("Flujo de retorno",
                   "La tercera consulta filtra las batallas 'sorpresa' y las reenvía al topic "
                   "<b>pokemon.alerts</b> (1 partición). Ese topic se inspecciona al final de la sesión.")]
    st += [Spacer(1, 10), data_table(
        ["Componente", "Rol", "Versión / detalle"],
        [
            ("Productor", "Genera y publica una batalla cada 2 s", "Python 3.12 + confluent-kafka"),
            ("ZooKeeper", "Metadatos y elección de líder de Kafka", "Confluent 7.5.3"),
            ("Kafka", "Cola distribuida y duradera", "Kafka 3.5 · 2 listeners"),
            ("Spark", "Procesa el flujo en micro-lotes", "3.5.3 · Java 17 · Scala 2.12"),
        ],
        [3.0 * cm, 7.0 * cm, W - 10.0 * cm])]

    st += [section("3", "Preparación del entorno")]
    st += [body("Antes de arrancar, comprueba que el equipo tiene lo necesario. Ejecuta estas tres líneas:")]
    st += [Spacer(1, 4), code(
        "podman --version\n"
        ".venv/bin/python -c \"import confluent_kafka; print(confluent_kafka.__version__)\"\n"
        "wc -l data/pokemon_dataset.csv")]
    st += [Spacer(1, 8), callout(
        "Particularidad de esta máquina",
        "El podman suelto usa una ruta de almacenamiento distinta y falla con "
        "'default OCI runtime crun not found'. Por eso todos los comandos de esta guía usan "
        "--root y --runroot. Las funciones del paso 0 evitan escribirlos cada vez.", "amber")]
    st += [Spacer(1, 8), body(
        "Los servicios usan <b>network_mode: host</b>: todos se ven entre sí en localhost y tú "
        "también desde tu navegador. No hace falta mapear puertos. Si hay otro proceso ocupando "
        "9092, 2181, 7077, 8080, 8081 o 4040, deténlo antes de continuar.")]

    st += [section("4", "Arranque manual, paso a paso")]

    st += [h2("Paso 0  ·  Cargar las ayudas de comando")]
    st += [body(
        "En esta máquina las funciones <b>pc</b> (podman-compose) y <b>p</b> (podman) ya se cargan en "
        "cada terminal nueva desde <b>~/.bashrc.d/pokemon-streaming.sh</b>. En otro equipo, defínelas con:")]
    st += [Spacer(1, 4), code(
        "PODMAN_ARGS=\"--root $HOME/.local/share/containers/storage \\\n"
        "  --runroot /run/user/1000/containers\"\n"
        "pc() { podman-compose --podman-args=\"$PODMAN_ARGS\" \"$@\"; }\n"
        "p()  { podman $PODMAN_ARGS \"$@\"; }")]
    st += [Spacer(1, 5), callout(
        "Comprobación", "type pc   y   p ps -a  deben mostrar la función y los contenedores del proyecto.")]
    st += [Spacer(1, 5), callout(
        "Si dice 'pc: command not found'",
        "La terminal se abrió antes de crear el archivo o estás en otro shell: ejecuta  "
        "source scripts/podman-env.sh  desde la carpeta del proyecto.", "amber")]

    st += [h2("Paso 1  ·  ZooKeeper")]
    st += [body("Es el primero: Kafka no puede arrancar sin él. Guarda los metadatos del clúster.")]
    st += [Spacer(1, 4), code("pc up -d zookeeper")]
    st += [Spacer(1, 5), callout("Comprobación", "p logs zookeeper | tail -3  debe terminar con 'binding to 0.0.0.0:2181'.")]

    st += [h2("Paso 2  ·  Kafka")]
    st += [body("Arranca el broker con dos listeners: 29092 para los contenedores y 9092 para tu equipo.")]
    st += [Spacer(1, 4), code("pc up -d kafka")]
    st += [Spacer(1, 5), callout(
        "Comprobación",
        "p ps --format '{{.Names}}\\t{{.Status}}' | grep kafka  debe decir 'healthy'. "
        "Espera hasta 20 s; el healthcheck prueba el puerto 29092.")]
    st += [Spacer(1, 5), callout(
        "Si falla",
        "Con 'KeeperException$NodeExistsException' queda un registro obsoleto del broker anterior. "
        "Basta con  p restart kafka ; el nodo efímero caduca al reiniciar.", "amber")]

    st += [h2("Paso 3  ·  Crear los topics")]
    st += [body("Un contenedor de un solo uso crea los dos topics y se detiene solo. No hace falta dejarlo corriendo.")]
    st += [Spacer(1, 4), code("pc up kafka-init")]
    st += [Spacer(1, 5), callout(
        "Comprobación",
        "p logs kafka-init  lista pokemon.battles y pokemon.alerts. El mensaje "
        "'topic already exists' es inofensivo: se usa --if-not-exists.")]

    st += [h2("Paso 4  ·  Spark master y worker")]
    st += [body("El master coordina los recursos; el worker aporta 2 cores y 1 GB de memoria.")]
    st += [Spacer(1, 4), code("pc up -d spark-master spark-worker")]
    st += [Spacer(1, 5), callout(
        "Comprobación",
        "Abre http://localhost:8080 y comprueba que aparece un worker con estado ALIVE.")]

    st += [h2("Paso 5  ·  Productor")]
    st += [body("Empieza a emitir batallas. Si Kafka aún no está listo, espera hasta 90 s y reintenta.")]
    st += [Spacer(1, 4), code("pc up -d producer\np logs -f producer")]
    st += [Spacer(1, 5), callout(
        "Comprobación",
        "Deben aparecer líneas numeradas cada 2 s: '#17  Thievul (Dark) venció a Trapinch en 3 rondas'.")]

    st += [h2("Paso 6  ·  Job de Spark Structured Streaming")]
    st += [body("El driver se conecta al master, descarga el conector de Kafka y lanza las tres consultas.")]
    st += [Spacer(1, 4), code("pc up -d spark-job\np logs -f spark-job")]
    st += [Spacer(1, 5), callout(
        "Comprobación",
        "La primera vez tarda 1–2 min en descargar los jars. Después aparecen 'Batch: 0', "
        "las tablas 'stats_ventana' y 'ranking', y el puerto 4040 activo.")]

    st += [h2("Paso 7  ·  Verificación global")]
    st += [Spacer(1, 4), code("p ps --format '{{.Names}}\\t{{.Status}}'")]
    st += [Spacer(1, 5), body(
        "Estado esperado: <b>zookeeper, kafka (healthy), spark-master, spark-worker, producer y "
        "spark-job</b> en 'Up'. <b>kafka-init</b> ya no aparece: terminó correctamente.")]

    st += [section("5", "Qué debe aparecer en pantalla")]
    st += [body("El job imprime dos tablas en consola cada 10 segundos. Esto es una salida real del laboratorio:")]
    st += [Spacer(1, 4), h2("Consulta 1 · ventanas deslizantes de 20 s")]
    st += [code(
        "Batch: 5\n"
        "+-------------------+-------------------+--------+-----------+----------------+---------+\n"
        "|desde              |hasta              |batallas|rondas_prom|vida_ganador_pct|sorpresas|\n"
        "+-------------------+-------------------+--------+-----------+----------------+---------+\n"
        "|2026-11-27 00:15:50|2026-11-27 00:16:10|10      |4.5        |47.1            |1        |\n"
        "|2026-11-27 00:16:00|2026-11-27 00:16:20|9       |4.6        |47.4            |2        |\n"
        "+-------------------+-------------------+--------+-----------+----------------+---------+")]
    st += [Spacer(1, 6), callout(
        "Regla rápida",
        "Una ventana completa de 20 s contiene 10 batallas (20 / 2). Las ventanas se solapan "
        "cada 10 s, así que cada batalla aparece en dos de ellas.")]
    st += [Spacer(1, 8), h2("Consulta 2 · ranking histórico")]
    st += [code(
        "Batch: 5\n"
        "+-----------+-----------+---------+\n"
        "|winner_name|winner_type|victorias|\n"
        "+-----------+-----------+---------+\n"
        "|Annihilape |Fighting   |1        |\n"
        "|Blaziken   |Fire       |1        |\n"
        "|Charizard  |Fire       |1        |\n"
        "+-----------+-----------+---------+")]
    st += [Spacer(1, 8), h2("Consulta 3 · alertas en el topic de salida")]
    st += [code(
        '[partición 0 | offset 0 | clave Rock] {"battle_id":"9dc55647-...",\n'
        '  "winner_name":"Sudowoodo","winner_total":410,\n'
        '  "loser_name":"Pidgeot","loser_total":479,"rounds":6}')]
    st += [Spacer(1, 6), body(
        "Las horas salen en UTC porque el job fija <b>spark.sql.session.timeZone=UTC</b>. "
        "Una 'sorpresa' significa que ganó el Pokémon con menor poder total; ocurre cerca de 1 de cada 9 combates.")]

    st += [section("6", "Inspeccionar los topics desde tu equipo")]
    st += [body("El consumidor de consola usa el puerto 9092. El modo -u evita que la salida quede en el búfer:")]
    st += [Spacer(1, 4), code(
        ".venv/bin/python -u scripts/consume.py pokemon.battles\n"
        ".venv/bin/python -u scripts/consume.py pokemon.alerts --from-beginning")]
    st += [Spacer(1, 6), body(
        "El primer comando muestra el flujo en vivo con su clave de partición; el segundo lee "
        "todas las alertas desde el principio. Cada ejecución usa un grupo de consumidor nuevo, "
        "así que no pierdes el sitio al salir con Ctrl+C.")]

    st += [section("7", "Ejecutar sin contenedores")]
    st += [callout(
        "Requisito previo",
        "Necesitas Java 17 y un Kafka 3.x con ZooKeeper escuchando en localhost:9092. "
        "En esta máquina no están instalados, así que la ruta recomendada es la de contenedores.", "amber")]
    st += [Spacer(1, 8), code(
        "python -m venv .venv && source .venv/bin/activate\n"
        "pip install -r requirements.txt\n"
        "bin/zookeeper-server-start.sh config/zookeeper.properties &\n"
        "bin/kafka-server-start.sh config/server.properties &\n"
        "bin/kafka-topics.sh --bootstrap-server localhost:9092 --create \\\n"
        "  --topic pokemon.battles --partitions 3 --replication-factor 1\n"
        "bin/kafka-topics.sh --bootstrap-server localhost:9092 --create \\\n"
        "  --topic pokemon.alerts --partitions 1 --replication-factor 1\n"
        "python producer/producer.py &\n"
        "SPARK_MASTER=\"local[2]\" STARTING_OFFSETS=earliest \\\n"
        "  spark-submit --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.3 \\\n"
        "  spark/streaming_job.py")]
    st += [Spacer(1, 8), body(
        "Con STARTING_OFFSETS=earliest el job relee todo el histórico del topic; con latest "
        "solo procesa mensajes nuevos. Si cambias el código del job y el checkpoint antiguo da error, "
        "borra los checkpoints antes de volver a arrancar.")]

    st += [section("8", "Resolución de problemas")]
    st += [data_table(
        ["Síntoma", "Causa probable", "Acción"],
        [
            ("'crun not found' al usar podman", "Ruta de almacenamiento distinta a la de esta máquina.", "Usar las funciones p() y pc() del paso 0."),
            ("'cannot open .../exec.fifo'", "Estado de crun obsoleto al limpiar /run/user/1000/crun o reiniciar.", "pc down y luego pc up para recrear los contenedores."),
            ("'pc: command not found'", "Terminal abierta antes de cargar las ayudas.", "source scripts/podman-env.sh (o abre una terminal nueva)."),
            ("Kafka 'NodeExistsException'", "Registro efímero del broker anterior en ZooKeeper.", "p restart kafka y esperar a healthy."),
            ("Spark no imprime nada", "Descarga inicial del conector de Kafka.", "Esperar 1–2 min y mirar p logs spark-job."),
            ("'Initial job has not accepted resources'", "Worker sin recursos o caído.", "Abrir http://localhost:8080 y reiniciar spark-worker."),
            ("Error de checkpoint al reiniciar", "El checkpoint guarda el plan de la consulta anterior.", "pc down -v para borrar checkpoints y volúmenes."),
            ("El job solo ve mensajes nuevos", "STARTING_OFFSETS=latest.", "Cambiar a earliest y limpiar checkpoints."),
            ("NoBrokersAvailable desde tu PC", "Kafka tarda en arrancar o se usó el nombre de red interna.", "Usar localhost:9092, nunca kafka:29092."),
        ],
        [5.0 * cm, 5.0 * cm, W - 10.0 * cm])]

    st += [section("9", "Actividades para el aula")]
    st += [data_table(
        ["#", "Actividad", "Tiempo", "Entregable"],
        [
            ("1", "Cambiar INTERVAL_SECONDS a 0.5 y comparar el número de batallas por ventana.", "10 min", "Captura antes/después."),
            ("2", "Añadir una consulta que cuente victorias por tipo en ventanas de 1 minuto.", "15 min", "Fragmento del job + salida."),
            ("3", "Calcular el porcentaje acumulado de sorpresas: sum(upset)/count(*).", "10 min", "Consulta y resultado."),
            ("4", "Cambiar la salida de la consulta 1 a Parquet en lugar de consola.", "10 min", "Archivos generados."),
            ("5", "Matar spark-job, reiniciarlo y comprobar que el ranking continúa.", "10 min", "Captura del ranking antes/después."),
            ("6", "Detener el productor 30 s y observar el efecto del watermark.", "10 min", "Explicación de 3 líneas."),
        ],
        [0.9 * cm, W - 6.9 * cm, 2.0 * cm, 4.0 * cm])]
    st += [Spacer(1, 8), callout(
        "Criterio de evaluación",
        "Se valora que el estudiante explique <b>por qué</b> ocurre cada efecto (ritmo, solapamiento, "
        "estado, offsets), no solo que la consulta imprima números.")]

    st += [section("10", "Apéndice · hoja de referencia rápida")]
    st += [code(
        "pc up -d zookeeper\n"
        "pc up -d kafka\n"
        "pc up kafka-init\n"
        "pc up -d spark-master spark-worker\n"
        "pc up -d producer\n"
        "pc up -d spark-job\n"
        "p logs -f spark-job\n"
        "p restart kafka\n"
        "pc down          # detener\n"
        "pc down -v       # detener y borrar checkpoints\n"
        ".venv/bin/python -u scripts/consume.py pokemon.alerts --from-beginning")]
    st += [Spacer(1, 10), HRFlowable(width="100%", thickness=0.7, color=LINE), Spacer(1, 6)]
    st += [Paragraph(
        "Interfaces: Spark Master http://localhost:8080 · Worker http://localhost:8081 · "
        "Job http://localhost:4040 · Kafka UI (opcional) http://localhost:8085 con "
        "'docker compose --profile ui up -d'.", S["small"])]

    st += [section("11", "Controlar el flujo con Airflow")]
    st += [body(
        "El proyecto incluye una instancia independiente de Airflow para controlar "
        "el ciclo de vida del stack. Airflow no mantiene el streaming infinito como "
        "una tarea: arranca, verifica y detiene los contenedores de "
        "<b>pokemon-streaming</b> mediante Podman.")]
    st += [body(
        "La instancia usa el puerto <b>8082</b>. Antes de arrancarla, habilita el "
        "socket de Podman en el host:")]
    st += [Spacer(1, 4), code(
        "systemctl --user enable --now podman.socket\n"
        "cd airflow\n"
        "AIRFLOW_UID=$(id -u) docker compose up --build -d")]
    st += [Spacer(1, 6), body(
        "Abre http://localhost:8082 con el usuario <b>admin</b> y la contraseña "
        "definida en <b>AIRFLOW_ADMIN_PASSWORD</b> (por defecto, admin). El DAG "
        "se llama <b>pokemon_streaming_control</b> y acepta las acciones "
        "<b>start</b>, <b>verify</b>, <b>stop</b> y <b>clean</b>.")]
    st += [Spacer(1, 4), code(
        "docker compose exec airflow-scheduler airflow dags trigger \\\n+  pokemon_streaming_control --conf '{\"action\":\"start\",\"n_messages\":3}'\n"
        "docker compose exec airflow-scheduler airflow dags trigger \\\n+  pokemon_streaming_control --conf '{\"action\":\"stop\"}'")]
    st += [Spacer(1, 6), body(
        "<b>start</b> comprueba Podman, levanta el stack, espera los topics y "
        "consume alertas de ejemplo. <b>verify</b> comprueba un stack ya activo. "
        "<b>stop</b> detiene los contenedores y <b>clean</b> también elimina los "
        "volúmenes y checkpoints.")]

    doc.build(st)
    print(f"Generado: {OUT}")


if __name__ == "__main__":
    build()
