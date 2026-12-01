<!--encabezado-grupo-->
> **Archivo:** `respuestas/0017-agente-catering.md`
> **Objetivo:** Registro 0017 — resultado: agente principal, base de la pauta y ampliaciones (rama feat/agente-catering).
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261130 1653 · **Última modificación:** 20261130 1653
<!--/encabezado-grupo-->

# Registro 0017 · Resultado — Agente principal y ampliaciones

**Fecha:** 2026-11-30 · Prompt: [`prompts_ejecutados/0017-agente-catering.md`](../prompts_ejecutados/0017-agente-catering.md).

## Qué se hizo

| Pauta | Implementación |
|---|---|
| Router + worker (1,0) | `src/agente_catering/graph.py`: router de 5 intenciones (LLM estructurado + respaldo por palabras clave) y ciclo ReAct propio (modelo ⇄ herramientas) con parada **P1–P4** en código; plantilla determinista de la cotización |
| A2A (0,5) | `clima.py`: encargo JSON a `agente_meteorologia` (+2 campos de Open-Meteo: prob. de lluvia y viento; prompt del especialista acepta encargos JSON) → reglas C1–C8 (`reglas.py`) |
| Seguridad (0,5) | gateway `X-API-Key` (existente) + roles `vendedor`/`supervisor` (`usuarios.rol_de`) + `flujo_pedido` con L7/L8/L9 **antes** de escribir + `POST /aprobar` solo supervisor + control anti-IDOR |
| Resiliencia (0,5) | modelo principal → `MODELO_RESPALDO` → ruta determinista; A2A → 1 reintento por réplica local → C7 con mensaje claro |
| Despliegue (0,5) | tablas `ejecuciones` y `cotizaciones`; `id_ejecucion` en cada respuesta; `GET /ejecuciones/{id}`, monitor con registro y Aprobar/Rechazar; `/api/ejecuciones/<id>` en el sitio |
| Ampliaciones | GraphRAG (`grafo.py`, tabla `grafo_aristas`), RAG (`data/catering/politicas/*`), MCP Mendoza, memoria (PostgresSaver compartido `src/memoria/checkpointer.py`), control (`aprobacion.py` con `interrupt()`) + eval versionado (`evals/`, 26 casos) |
| Entrega | README con la ficha mínima, `evidencias/entrega/`, `tools/qa_entrega.py` retargeteado a sabores.etmk.cl, `tools/eval_catering.py`, `tools/cargar_catering.py`, guía de despliegue §8b |

Higiene heredada de taller2 corregida: `CONVENCIONES.md` (encabezado con `Proyecto:`, bitácora `NNNN-tema`,
flujo PR en vez de "push tras cada paso"), `tools/qa_entrega.py` (apuntaba a tarea2curso2).

## Estado (reglas §7: cifra + comando)

- **Compila e integra (2/3):** `uv run pytest -q` → **241 passed, 10 skipped** (antes 191/10).
  `uv run python -m tools.eval_catering` → **26/26**. Recorrido por el gateway:
  `tools/evidencia_local_catering.py` (401/401/200…, bloqueos, 403, aprobación, fallo controlado).
- **Funciona en producción (3/3): NO verificado todavía.** Requiere merge + deploy del PM (guía §8b) y luego
  `QA_USUARIO=… QA_CLAVE=… uv run python tools/qa_entrega.py`.

## Lo simulado (y por qué)

En esta máquina no hay `GOOGLE_API_KEY` ni acceso a los servicios de la VPS: las pruebas locales usan un
**modelo con guion** y un **pronóstico fijo** en lugar del especialista real. Todo lo demás (grafo, gateway,
reglas, permisos, aprobación, registro) corre de verdad. La revisión de seguridad automática del commit
detectó un IDOR (un vendedor podía actuar sobre cotizaciones ajenas por número): **corregido** y con test.

## Pendientes

1. PM: revisar el PR, mergear, desplegar (§8b: variables nuevas, `tools.cargar_catering`, reinicios) y
   crear un usuario `supervisor`.
2. QA en vivo con `tools/qa_entrega.py` y anexar `qa_vivo_*.json` a `evidencias/entrega/`.
3. Verificar en vivo el parseo del MCP Meteosource (formato tolerante; si no calza cae al respaldo y lo dice).
4. Reserva (observabilidad) no implementada; no se necesita para el 7,0 si las ampliaciones pasan en vivo.
