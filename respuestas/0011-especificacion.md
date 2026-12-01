<!--encabezado-grupo-->
> **Archivo:** `respuestas/0011-especificacion.md`
> **Objetivo:** Registro 0011 — resultado: especificación del sistema.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 2233 · **Última modificación:** 20261128 2233
<!--/encabezado-grupo-->

# Registro 0011 · Resultado — Especificación

**Fecha:** 2026-11-28.

## 1. Entregable

`docs/requerimientos/especificacion.md` — "qué debe hacer el sistema", con:
- **Requisitos con ID** por área: alcance/actores, catálogo (`REQ-CAT`), agente principal (`REQ-AG`),
  A2A/clima (`REQ-A2A`), reglas climáticas (`REQ-CLI-C1..C8`), límites/control (`REQ-LIM`), cotización
  (`REQ-COT`), no funcionales (`REQ-NF-*`) y ampliaciones (`REQ-AMP-*`).
- Marca **[D] decidido / [O] observado** y **estado ✅/◐/🚧** en cada requisito.
- **Verificación sin leer código** por requisito (P3 de la constitución).
- **Mapeo pauta → requisitos → estado**, **trazabilidad a E1–E12**, "lo que NO es" y decisiones abiertas.

## 2. Lectura del estado (según la especificación)

- **✅ Observado** sostiene la infraestructura: persistencia PostgreSQL+InMem, gateway X-API-Key,
  seguridad base, 3 sitios, catálogo de 3 cocinas editable.
- **🚧 Pendiente** se concentra en `agente_catering` y sus flujos (router+worker, reglas de clima,
  límites L7–L9, registro `ejecuciones`), que es el próximo hito.

## 3. Nota

La especificación **no reemplaza** la PROPUESTA (que sigue siendo el diseño del grupo): la ordena en
requisitos citables para PRs, tests y evidencias. Cierra el par con la constitución (registro 0006).
