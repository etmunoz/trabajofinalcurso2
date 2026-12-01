<!--encabezado-grupo-->
> **Archivo:** `ROADMAP.md`
> **Objetivo:** Ruta de ejecución PROPUESTA (razonable, ordenada por dependencias) para el Trabajo Final.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 1541 · **Última modificación:** 20261201
<!--/encabezado-grupo-->

# ROADMAP — Trabajo Final Curso 2 ("Catering Sabores de Chile")

Ruta de ejecución **propuesta**. No reemplaza el diseño acordado con el grupo
([`docs/PROPUESTA.txt`](docs/PROPUESTA.txt), v3) ni las decisiones de aislamiento
([`PLAN.md`](PLAN.md)): los **ordena en hitos** con criterio de dependencia y los amarra a los puntos de
la **pauta** ([`docs/Pauta_tarea_final_Curso_2.pdf`](docs/Pauta_tarea_final_Curso_2.pdf)).

Regla de la pauta que guía el orden: **primero toda la base (3,0 → nota 4,0); recién con la base
completa suman las ampliaciones (hasta +3,0 → 7,0).** Un extra fallido no descuenta la base.

## Estado actual — Hitos 0–8 ✅ **desplegados y verificados en vivo** (2026-12-01)

> **Ya no falta deploy ni QA.** Todo está en `main` y corriendo en `https://sabores.etmk.cl`:
> mergeado, desplegado y comprobado **llamando al sistema**
> ([`evidencias/entrega/estado_operativo_20261201.txt`](evidencias/entrega/estado_operativo_20261201.txt)).
>
> Medido hoy en `main`: `env -u PG_DSN uv run pytest -q` → **310 passed, 10 skipped**; eval
> versionado offline `uv run python -m tools.eval_catering` → **26/26**. La suite corre además en
> **GitHub Actions** en cada PR.
>
> **Lo único sin demostrar es el canal de voz**: está desplegado y servido, pero no hay grabación,
> y no se puede generar por software → [`docs/EVIDENCIA-DE-VOZ.md`](docs/EVIDENCIA-DE-VOZ.md).
> Aparte, el **MCP de Meteosource** no entrega datos (clave rechazada): el camino MCP funciona por
> el **servidor propio** (ADR-0002), con la degradación visible en la traza.

### Hito 0 ✅

- Separación aislada: repo `etmunoz/trabajofinalcurso2`, clon de tarea_2 con copia selectiva (agentes
  `meteorologia`, `meteo_mcp`, `cocinachilena`, `administrador` + infra RAG/MCP), secretos locales,
  puertos 2027/8820/8821/8822, URLs `sabores.etmk.cl` / `monitorsabores.etmk.cl`.
- Documentación refactorizada + `deploy/GUIA-DESPLIEGUE-VPS.md` + bitácora (registro 0001).
- **Catálogo de 3 cocinas** estructurado: `src/catalogo/datos.py` (70 ingredientes con costo/unidad/kcal/
  alérgenos + 40 recetas: 20 chilenas, 10 peruanas, 10 chinas), esquema `deploy/sql/catalogo.sql`,
  cargador `tools/cargar_catalogo_pg.py` y 40 docs para el RAG (`data/catering/recetas/`).

---

## Hito 1 ✅ · Rewiring del clon y entorno  *(base: habilita todo)*
**Objetivo:** dejar el clon coherente y la suite en verde.
- `langgraph.json`, `src/fichas.py`, default de `catalogo.py` → solo los 4 agentes conservados.
- Depurar/ajustar tests ligados a agentes podados (`test_tarea2.py`, etc.); `uv sync`; suite verde.
- Resolver **D6** (nombres de aislamiento: servicios `tfc2-*`, `/etc/tfc2.env`, rol/base `tfc2`, índice
  `tfc2_catering_rag`) — ya propuestos; confirmar.
**Entregable:** repo que levanta `langgraph dev` (:2027) y pasa `pytest`.
**✅ Verificado** (2026-11-28, cifra de ese día): `langgraph.json` + `src/fichas.py` + default de
`catalogo.py` con los 4 agentes; `pytest -q` → 191 passed, 10 skipped. **Hoy la suite va en 310.**

## Hito 2 ✅ · Persistencia a PostgreSQL (sin SQLite)  *(transversal; PLAN §5, D4)*
**Objetivo:** toda la persistencia en PostgreSQL (instancia **compartida de producción** → rol/base
dedicados `tfc2`) con **InMem** de fallback (tolerancia total).
- Aplicar `deploy/sql/catalogo.sql` y cargar el catálogo con `tools/cargar_catalogo_pg.py`.
- Migrar el **costeo** (`bd_recetas.py`) para que lea el catálogo desde PostgreSQL (y filtre por cocina).
- Migrar `src/memoria/bd.py`, config y usuarios a PostgreSQL (reutilizable el `bd.py` Postgres+InMem del
  recetario como base, **D4**).
- **App de administración** (`src/canales/admin.py`, `tfc2-admin` `:8823`, sitio
  `administrasabores.etmk.cl`): CRUD de usuarios, allowlist, config, perfiles y catálogo, sobre la
  misma capa de datos.
**Entregable:** costeo, memoria, config y login sin SQLite; si Postgres cae, el sistema sigue (InMem).
**✅ Verificado:** `src/catalogo/` (40 recetas de 3 cocinas, 70 ingredientes) + `src/memoria/bd.py` +
`src/config/almacen.py`; `bd_recetas.py` **delega** en el catálogo único; app admin (`:8823`) edita
el catálogo y lo ve el agente. Sin `*.sqlite` en disco (fuera de alcance declarado: `bd_clima.py`).

## Hito 3 ✅ · Agente principal `agente_catering` (router + worker ReAct)  *(pauta: 1,0)*

> ✅ `src/agente_catering/graph.py`: router (LLM estructurado + respaldo por palabras clave) y ReAct con parada P1–P4.
**Objetivo:** el mismo agente clasifica la intención **y** ejecuta el trabajo (lo que exige la pauta).
- Router de 5 intenciones (cotizar/modificar/consultar/confirmar/fuera_alcance) con salida estructurada
  + respaldo por palabras clave (PROPUESTA §3).
- Worker/ReAct del flujo de cotización: `costear_menu`, `verificar_restricciones`, `aplicar_reglas_clima`,
  `calcular_logistica`, con **condición de parada explícita** (P1–P4).
- Decidir **D1** (vive en la capa FastAPI con `PostgresSaver` → habilita ReAct durable + `interrupt`) y
  **D2/D3** (reutilizar `coordinador/a2a.py`+`catalogo.py`; ¿`administrador` lo absorbe el principal?).
**Entregable:** dos solicitudes activan flujos distintos (cotizar vs consultar) con un ciclo ReAct visible.

## Hito 4 ✅ · Delegación A2A al clima + reglas climáticas  *(pauta: 0,5)*
**Objetivo:** en un flujo, el principal **encarga a `meteorologia` por A2A** y usa el resultado.
- `consultar_clima_evento(comuna, fecha)` → mapa comuna→ciudad de referencia → A2A a `meteorologia`.
- Reglas deterministas C1–C8 (`aplicar_reglas_clima`) y su efecto en menú/logística (PROPUESTA §4).
**Entregable:** evidencia encargo → respuesta del especialista → regla aplicada (p. ej. carpa obligatoria).

## Hito 5 ✅ · Seguridad, control y resiliencia  *(pauta: 0,5 + 0,5)*
**Objetivo:** proteger el servicio y manejar fallos sin inventar.
- **Seguridad:** gateway `API_KEY` (existe) + roles (`vendedor`/`supervisor`) + bloqueos L7–L9;
  `confirmar_pedido`/`enviar_cotizacion` validan permisos **fuera** del ciclo ReAct.
- **Resiliencia:** `with_fallbacks` a `MODELO_RESPALDO`, fallback local del A2A y mensaje claro (C7); sin
  reintentos infinitos (máx. 1 por herramienta; `recursion_limit`).
**Entregable:** 401 sin clave; acción no autorizada bloqueada sin ejecutarse; un fallo provocado degrada
con mensaje claro.

## Hito 6 ◐ · Despliegue aislado + registro  *(pauta: 0,5 → cierra la base = 4,0)*

> **Ya hecho:** el despliegue aislado está operativo en la VPS con los tres sitios publicados
> (`sabores` → `:8821`, `monitorsabores` → `:8822`, `administrasabores` → `:8823`), servicios `tfc2-*`,
> `/etc/tfc2.env` y rol/base `tfc2`. ✅ Tabla `ejecuciones` + `id_ejecucion` en cada respuesta, visibles en
> el monitor y en `/api/ejecuciones/<id>`. ⏳ Falta desplegar la rama (PM).
**Objetivo:** servicio desplegado que el docente pueda probar, con registro de ejecuciones.
- Tabla `ejecuciones` (en PostgreSQL) + `id_ejecucion` en cada respuesta, visible en el monitor.
- Despliegue en la VPS con `deploy/GUIA-DESPLIEGUE-VPS.md` (rol/base `tfc2`, `/etc/tfc2.env`, servicios
  `tfc2-*`, sitios `sabores`/`monitorsabores` con SSL + Force-HTTPS + HSTS).
**Entregable:** `curl` con `X-API-Key` al servicio público → `id` → misma fila en el monitor. **Nota 4,0.**

---

## Hito 7 ✅ · Ampliaciones (con la base completa; hasta +3,0 → 7,0) — **las cinco operativas y verificadas en vivo**
Orden sugerido por reutilización (cada una con **prueba reproducible**; PROPUESTA §7):
1. **Memoria persistente (+0,5):** hilos en PostgreSQL (checkpointer); retomar una cotización tras reinicio.
2. **MCP (+0,5):** clima de Mendoza vía `meteo_mcp`. Cadena del ADR-0002: Meteosource →
   **servidor MCP propio** (`:8824`, sin clave de terceros) → Open-Meteo directo. **Hoy responde el
   propio**, porque la clave de Meteosource está rechazada.
3. **RAG documental (+0,5):** indexar en **tu Redis** (índice `tfc2_catering_rag`) los docs de
   `data/catering/recetas/` + `politica_clima.md` + contrato/alérgenos; el agente cita fuentes.
4. **Control/evaluación (+0,5):** aprobación humana con `interrupt()` (supervisor en el monitor) +
   `evals/casos_catering.jsonl` versionado (pronósticos fijos para reproducir el clima).
5. **GraphRAG (+1,0):** grafo receta–ingrediente–alérgeno–proveedor; pregunta que conecta datos.
6. *(Reserva +0,5)* rendimiento/observabilidad: comparación antes/después del router.
**Meta:** base 3,0 + GraphRAG 1,0 + RAG 0,5 + MCP 0,5 + memoria 0,5 + control 0,5 = **7,0** (con 0,5 de reserva).

## Hito 8 ◐ · Evidencias y entrega — locales en `evidencias/entrega/`; ⏳ QA en vivo tras el deploy
- Capturar evidencias por criterio en `evidencias/` (dos recorridos, ReAct, A2A, seguridad, fallo,
  desplegado, y cada ampliación declarada) — ver PROPUESTA §11.
- Ficha mínima para reproducir (README/entrega) y **credenciales de prueba al docente por correo**
  (nunca en el repo).

---

## Reparto sugerido (PROPUESTA §9; ajustable)
- **Fabio Durán:** `agente_catering` (router + ReAct), seguridad y roles, control/aprobación y evals,
  evidencias end-to-end.
- **Gustavo Reyes:** delegación A2A con `meteorologia`, reglas climáticas C1–C8, MCP, resiliencia.
- **Ezequiel Muñoz:** catálogo de 3 cocinas (✅ base hecha), GraphRAG, RAG documental, datos de ejemplo.

## Dependencias (resumen)
`Hito 1 → 2 → 3 → 4 → 5 → 6 (base, nota 4,0) → 7 (ampliaciones) → 8 (entrega)`. El Hito 2 (PostgreSQL)
es transversal y conviene antes del 3. Las decisiones **D1–D8** del PLAN se resuelven en los hitos 1–3.
