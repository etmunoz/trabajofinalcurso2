<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0004-hito2-postgresql.md`
> **Objetivo:** Registro 0004 — prompt ejecutado: Hito 2, migrar la persistencia a PostgreSQL (sin SQLite).
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 1715 · **Última modificación:** 20261128 1715
<!--/encabezado-grupo-->

# Registro 0004 · Prompt ejecutado — Hito 2: PostgreSQL (sin SQLite)

**Fecha:** 2026-11-28 · **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".

## Instrucción del usuario

- «Hito 2 — PostgreSQL (sin SQLite) — migrar memoria/config/usuarios/catálogo; con eso el CRUD del
  catálogo (ingredientes/costos) en la app admin pasa de lectura a editable.»
- «¿el catálogo lo dejaste en PostgreSQL?» → activar PostgreSQL de verdad en la VPS.
- «no te olvides, prompts, resultados, evidencia, commitear, pushear y deployar a la VPS.»

## Alcance ejecutado

Migrar toda la persistencia a **PostgreSQL primario + InMem fallback** (sin SQLite): memoria, config,
usuarios y **catálogo**; dejar el **catálogo editable** en la app admin; **activar PostgreSQL** en la VPS
(rol/base `tfc2` + `PG_DSN`) y verificar end-to-end. Desplegado y verificado.

Resultado en [`respuestas/0004-hito2-postgresql.md`](../respuestas/0004-hito2-postgresql.md);
evidencia en [`evidencias/0004-postgresql/EVIDENCIAS.md`](../evidencias/0004-postgresql/EVIDENCIAS.md).
