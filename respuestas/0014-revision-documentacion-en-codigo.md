<!--encabezado-grupo-->
> **Archivo:** `respuestas/0014-revision-documentacion-en-codigo.md`
> **Objetivo:** Registro 0014 — resultado de la revisión de documentación-en-código (§4).
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 2252 · **Última modificación:** 20261128 2252
<!--/encabezado-grupo-->

# Registro 0014 · Resultado — Revisión de documentación-en-código

**Fecha:** 2026-11-28. Reporte completo:
[`docs/revisiones/revision_documentacion_en_codigo_20261128_2251.md`](../docs/revisiones/revision_documentacion_en_codigo_20261128_2251.md).

## Hallazgos (resumen)

1. **Encabezado §4.1 — plantilla ≠ realidad.** Dos estilos; la mayoría (legacy T2, ~70 archivos) **no**
   trae `Proyecto:`, y la §4.1 lo exige → no son 79 defectos, es un desajuste de la regla.
   **Recomendación:** quitar `Proyecto:` del canon (5 campos). + ~10 incompletos reales (falta
   `Última modificación`/`Grupo`) y 8 sin encabezado (`__init__.py` + `qa_entrega.py`).
2. **Docstrings §4.2:** 676 funciones, **54 %** con docstring, **28 %** con formato O/E/S; **93 no triviales
   sin docstring** (sobre todo handlers y helpers de `src/canales/*`, y `app.py::consulta`).
3. **Tamaño §4.4:** `src/canales/web.py` (563, real) y `tools/coordinador_web.py` (749, **muerto**).
4. **Docs:** 3 reales sin encabezado (`ARQUITECTURA.txt`, `LEAME.txt`, `adopcion_ingenieria.md`); el resto
   exentos (corpus generado, reportes generados, evidencia cruda, `CLAUDE.md`).

## Decisión

No se editó nada (es revisión). La **corrección** se hará en un **PR aparte**, empezando por que el PM
decida el **canon del encabezado** (recomendado: sin `Proyecto:`). Luego: pasada de encabezados,
docstrings prioritarios (gateway + handlers) y partir `web.py`. No bloquea el `agente_catering`.
