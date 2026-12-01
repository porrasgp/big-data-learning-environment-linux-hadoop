# `docs/` — teoría y diagramas del pipeline

Documentación de apoyo para entender el flujo antes de ejecutarlo. No contiene
código ni datos.

| Archivo | Qué explica |
|---|---|
| [`flujo.md`](flujo.md) | Diagramas del núcleo local (dump → CSV → Medallion) y del flujo completo (HDFS y PostgreSQL) |
| [`medallion.md`](medallion.md) | Objetivo de cada capa, qué se transforma y por qué se conservan los rechazos |

## Cuándo usar cada documento

- Antes de la primera ejecución: `flujo.md` para ver el orden de los scripts.
- Al revisar una capa: `medallion.md` para saber qué debe contener bronze,
  silver y gold.
- Para la entrega del proyecto final: ambos documentos justifican las decisiones
  de diseño y las validaciones.

La guía paso a paso está en [`../MANUAL_EJECUCION.md`](../MANUAL_EJECUCION.md) y
la versión extensa en [`../manual/manual.pdf`](../manual/manual.pdf).
