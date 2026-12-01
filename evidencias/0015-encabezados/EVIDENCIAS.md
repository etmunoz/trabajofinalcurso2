<!--encabezado-grupo-->
> **Archivo:** `evidencias/0015-encabezados/EVIDENCIAS.md`
> **Objetivo:** Registro 0015 — evidencias de la estandarización de encabezados.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 2259 · **Última modificación:** 20261128 2259
<!--/encabezado-grupo-->

# Registro 0015 · Evidencias — Estandarizar encabezados

## E1 · Alcance del cambio

```
86 archivos .py estandarizados (mayoría +Proyecto; 7 con encabezado nuevo)
 3 docs con encabezado agregado: ARQUITECTURA.txt, LEAME.txt, docs/adopcion_ingenieria.md
 1 herramienta alineada al canon: tools/aplicar_encabezados.py (+Proyecto)
```

## E2 · Diff representativo (src/api/app.py) — solo agrega, no reescribe

```
+ # Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
- # Última modificación: 20261117 1941
+ # Última modificación: 20261128
```

## E3 · Verificación de cumplimiento (post-cambio)

```
.py que incumplen los 6 campos (Archivo/Objetivo/Proyecto/Grupo/Creación/Última modificación): 0
docs reales sin encabezado (excluyendo generados y CLAUDE.md): 0
```

## E4 · Suite

```
uv run pytest -q  ->  191 passed, 10 skipped   (2026-11-28)
```
