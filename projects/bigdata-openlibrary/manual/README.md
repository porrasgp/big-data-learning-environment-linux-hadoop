# `manual/` — guía extensa y generador del PDF

Contiene la fuente del manual y el script que la convierte en PDF. El PDF es el
documento que se entrega o se imprime para seguir el proyecto paso a paso.

| Archivo | Función |
|---|---|
| `manual.md` | Fuente en Markdown de la guía extensa |
| `generar_pdf.py` | Maqueta el PDF con ReportLab (tablas, diagramas y bloques de código) |
| `generar_pdf.sh` | Comprueba que exista `reportlab` y ejecuta el generador |
| `manual.pdf` | PDF generado; no se edita a mano |

## Regenerar el PDF

```bash
cd projects/bigdata-openlibrary
source entorno.sh
ol_detectar_venv "pyspark"
bash manual/generar_pdf.sh
```

`reportlab` está en `requirements.txt`. Si falta:

```bash
"$VENV/bin/python3" -m pip install reportlab==5.1.0
```

Edita siempre `manual.md` y vuelve a generar el PDF. El manual de ejecución
resumido está en [`../MANUAL_EJECUCION.md`](../MANUAL_EJECUCION.md).
