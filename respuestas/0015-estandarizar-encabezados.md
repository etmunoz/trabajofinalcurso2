<!--encabezado-grupo-->
> **Archivo:** `respuestas/0015-estandarizar-encabezados.md`
> **Objetivo:** Registro 0015 — resultado: PR de estandarización de encabezados.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 2259 · **Última modificación:** 20261128 2259
<!--/encabezado-grupo-->

# Registro 0015 · Resultado — PR: estandarizar encabezados

**Fecha:** 2026-11-28. **Rama:** `docs/encabezados-estandar`.

## Qué cambió

- `tools/aplicar_encabezados.py` → canon de **6 campos** (agrega `Proyecto:`), para que la herramienta no
  borre `Proyecto:` en futuras corridas.
- **89 archivos** estandarizados (86 `.py` + 3 docs). El diff es mecánico: en los legacy, una línea
  `# Proyecto: …` y la fecha de `Última modificación`.

## Verificación

- `.py` que incumplen los 6 campos: **0**.
- Docs reales sin encabezado: **0** (quedan exentos los generados: corpus de recetas, `docs/referencias/`,
  evidencias `.txt`, y `CLAUDE.md` que es `@AGENTS.md`).
- Suite: **191 passed, 10 skipped** (los encabezados son comentarios; no afectan el runtime).

## Decisión de alcance

Este PR es **solo encabezados** (la "forma estándar" que faltaba). Lo demás del reporte de revisión
(docstrings §4.2, partir `web.py` §4.4, retiro de código muerto) va en **PRs separados**.
