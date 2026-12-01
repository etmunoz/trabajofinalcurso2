<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0002-despliegue-vps.md`
> **Objetivo:** Registro 0002 — prompt ejecutado: dejar el sistema operativo con los agentes en la VPS.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 1629 · **Última modificación:** 20261128 1629
<!--/encabezado-grupo-->

# Registro 0002 · Prompt ejecutado — Despliegue operativo en la VPS

**Fecha:** 2026-11-28 · **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".

## Instrucción del usuario (lo esencial)

- «necesito que dejemos operativo el sistema funcionando con los agentes en la VPS, cómo avanzamos a
  ello.»
- «vamos lento por favor» — despliegue guiado paso a paso.
- «GOOGLE_API_KEY y API_KEY usa las mismas de t2c2.»
- «revisa los números de los puertos, que sean los correctos.»
- «registra, prompts, resultado y evidencia.»

## Alcance ejecutado en este registro

Desplegar la base operativa (4 agentes heredados) en la VPS y dejarla **corriendo** detrás del gateway,
con verificación end-to-end. **Persistencia en InMem/SQLite por ahora** (la migración a PostgreSQL es el
Hito 2 del [`ROADMAP.md`](../ROADMAP.md)). Publicación pública (ISPConfig) queda como paso siguiente.

Resultado en [`respuestas/0002-despliegue-vps.md`](../respuestas/0002-despliegue-vps.md); evidencia en
[`evidencias/0002-deploy-vps/EVIDENCIAS.md`](../evidencias/0002-deploy-vps/EVIDENCIAS.md).
