<!--encabezado-grupo-->
> **Archivo:** `evidencias/0011-especificacion/EVIDENCIAS.md`
> **Objetivo:** Registro 0011 — evidencias de la especificación.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 2233 · **Última modificación:** 20261128 2233
<!--/encabezado-grupo-->

# Registro 0011 · Evidencias — Especificación

## E1 · Archivo producido

```
docs/requerimientos/especificacion.md
```

## E2 · Fuentes usadas (trazabilidad)

```
docs/PROPUESTA.txt (v3)   -> alcance, intenciones, L1–L12, C1–C8, escenarios E1–E12, base/ampliaciones
docs/Pauta_...pdf          -> criterios de nota (mapeo §5)
PLAN.md                    -> decisiones D1–D8, aislamiento, estado construido
estado real del repo       -> lo marcado [O] observado (persistencia PG, 3 sitios, catálogo, gateway)
```

## E3 · Cobertura de requisitos (conteo por marca)

```
$ grep -cE "REQ-" docs/requerimientos/especificacion.md      # identificadores citados
(varias decenas de requisitos con ID, agrupados por área)
Observado ✅ : infraestructura (persistencia, gateway, seguridad base, 3 sitios, catálogo 3 cocinas)
Pendiente 🚧 : agente_catering y sus flujos (router+worker, clima C1–C8, L7–L9, ejecuciones)
```

## E4 · Suite (sin cambios de código)

```
uv run pytest -q  ->  191 passed, 10 skipped   (2026-11-28, tras el merge del PR #1)
```
