# `docs/` — guía docente

Documentación de apoyo para impartir o seguir el laboratorio.

| Archivo | Contenido |
|---|---|
| `manual-docente.pdf` | Guía con arranque manual, comprobaciones, conceptos y actividades |

El PDF se genera a partir de `scripts/generar_manual.py`. Para regenerarlo:

```bash
cd projects/pokemon-streaming
python3 -m venv .venv
source .venv/bin/activate
pip install reportlab
python scripts/generar_manual.py
```

El resultado se sobrescribe en `docs/manual-docente.pdf`. El README de la raíz
del proyecto contiene la explicación conceptual y los ejercicios propuestos.
