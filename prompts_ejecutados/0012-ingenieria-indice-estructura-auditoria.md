<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0012-ingenieria-indice-estructura-auditoria.md`
> **Objetivo:** Registro 0012 — prompt ejecutado: índice del README + estructura (historicos/manuales) + auditoría ligera.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 2234 · **Última modificación:** 20261128 2234
<!--/encabezado-grupo-->

# Registro 0012 · Prompt ejecutado — Ingeniería: índice, estructura y auditoría

**Fecha:** 2026-11-28 · **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".

## Instrucción del usuario (PM)

- «fortalece esto: Índice único de documentación (paso 5) … un bloque en el README que liste qué
  documento responde qué … 10 minutos y cualquiera encuentra todo sin bucear en docs/.»
- «ADOPTA ESTO: Convención historicos/ + carpeta de manuales (paso 4, ligero) … adoptar dos convenciones
  estructurales: docs/historicos/ y docs/manuales/. Es estructura, no contenido nuevo.»
- «Y TERMINEMOS CON ESTO: Auditoría ligera (paso 7) … scripts heredados sin uso claro
  (tools/coordinador_web.py, evidencia_robustez.py). Un barrido de código muerto + referencias cruzadas.»

## Alcance ejecutado (estándar de ingeniería, pasos 4, 5 y 7)

- **Paso 5 (readme):** bloque "Documentación — dónde está cada cosa" en `README.md` (tabla índice).
- **Paso 4 (estructura, ligero):** `docs/historicos/` y `docs/manuales/`, cada uno con su README de
  convención. No se reorganiza el resto.
- **Paso 7 (auditoría):** reporte `docs/referencias/auditoria-codigo-muerto.md` (no borra nada).
- Se actualizó `docs/adopcion_ingenieria.md` (pasos 4~, 5✅, 6~, 7✅).

Resultado en [`respuestas/0012-ingenieria-indice-estructura-auditoria.md`](../respuestas/0012-ingenieria-indice-estructura-auditoria.md);
evidencia en [`evidencias/0012-ingenieria/EVIDENCIAS.md`](../evidencias/0012-ingenieria/EVIDENCIAS.md).
