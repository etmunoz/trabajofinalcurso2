<!--encabezado-grupo-->
> **Archivo:** `docs/MEJORAS_FUTURAS.md`  
> **Objetivo:** Backlog de mejoras y decisiones pendientes (ampliaciones de la pauta + dudas abiertas)  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261118 1320 · **Última modificación:** 20261128 1830
<!--/encabezado-grupo-->

# Mejoras futuras (backlog)

Ideas y trabajo acordado pero **no implementado** aún. Este proyecto **deriva de `tarea_2_curso_2`**;
la infraestructura y la persistencia ya están listas (Hitos 0–2), y lo que falta es **el caso de
catering en sí** (Hitos 3–7 del [`ROADMAP.md`](../ROADMAP.md)). Al tomar un ítem, dejar su registro
en `prompts_ejecutados/` + `respuestas/` + `evidencias/` y actualizar
[`ARQUITECTURA.md`](ARQUITECTURA.md) en el mismo commit (reglas §10). Fuentes:
[`ROADMAP.md`](../ROADMAP.md), [`PLAN.md`](../PLAN.md) §7–§9 y
[`docs/PROPUESTA.txt`](PROPUESTA.txt) §6–§8.

## A. Rewiring del clon · ✅ HECHO (Hito 1)

El aislamiento respecto de `tarea_2_curso_2` está completo: `langgraph.json` y `src/fichas.py` con los
**4** agentes conservados, el default de `A2A_GRAFOS_LOCALES` en `src/coordinador/catalogo.py` corregido,
y la suite en verde (`pytest -q` → **191 passed, 10 skipped**).

Lo que queda de esta línea, menor:

- **`tools/reset_evaluador.py` quedó roto** por la migración del Hito 2: apunta a `logs/memoria.sqlite`,
  que ya no existe (el store vive en PostgreSQL+InMem). Hay que reescribirlo contra `src/memoria/bd.py`
  o retirarlo.
- **Scripts heredados sin consumidor claro** en este proyecto: `tools/coordinador_web.py`,
  `tools/evidencia_robustez.py`, `tools/empaquetar_entrega.py` (ver `docs/adopcion_ingenieria.md`).
- **`src/agente_meteorologia/bd_clima.py`** sigue usando `logs/clima.sqlite` (caché de pronósticos).
  Declarado **fuera del alcance** de "sin SQLite" (no es dato de la app); confirmar o migrar.

## B. Ampliaciones de la pauta (apuntan a 7,0 · PROPUESTA §7)

> Van **después** de la base (Hitos 3–6). La regla de la pauta: un extra solo suma con la base completa.

Objetivo: base 3,0 (nota 4,0) + **+3,0** en ampliaciones (con 0,5 de reserva).

1. **GraphRAG (+1,0).** Grafo Receta–Cocina–Ingrediente–Alérgeno–Proveedor–Temporada–Calor; carga desde
   el catálogo; herramienta `buscar_grafo`. Backend por decidir (ver duda D5). Evidencia: recorrido +
   respuesta que lo cita.
2. **RAG documental (+0,5).** Ya existen los 40 `.md` de recetas en `data/catering/recetas/`; **faltan**
   `politica_clima.md` (umbrales C1–C8), condiciones del contrato y manipulación de alimentos. Sobre
   [`src/rag/`](../src/rag/) con **índice propio `tfc2_catering_rag`** (ya es el default en
   `src/rag/rag.py`). Evidencia: pregunta → fragmentos + fuente → respuesta citada.
3. **MCP de clima mundial (+0,5).** Ruta Mendoza vía `meteo_mcp` / `src/integraciones/mcp_langchain.py`
   (Meteosource, con respaldo keyless Open-Meteo). Evidencia: llamada `get_forecast` → efecto en la
   cotización.
4. **Memoria persistente (+0,5).** `PostgresSaver` con hilo `usuario:sesion`: cotización guardada →
   reinicio del servicio → se modifica en el mismo hilo sin volver a pedir los datos (ADR-0001).
5. **Control / evaluación (+0,5).** Aprobación humana con `interrupt()` (la decisión del supervisor
   cambia el resultado) + casos versionados (`evals/casos_catering.jsonl` + pronósticos fijos) corridos
   con pytest.
6. **RESERVA: rendimiento/costo/observabilidad (+0,5).** Solo si alguna anterior falla (un extra fallido
   no descuenta). P. ej. router por palabras clave + LLM solo si hay duda, medido en `ejecuciones`.

## C. Decisiones abiertas (PLAN §9 — D1–D8)

- **D1 · ¿Dónde vive `agente_catering`?** ✅ **RESUELTA: capa FastAPI con `PostgresSaver`** (habilita
  ReAct durable + `interrupt` + memoria). Ver `reglas_desarrollo.md` §3.1 y ADR-0001.
- **D2 · ¿Se retira el `coordinador` como entrada** y se reutiliza su `a2a.py`/`catalogo.py` dentro de
  `agente_catering`? *Rec: sí; la entrada del gateway pasa a `agente_catering`.*
- **D3 · ¿Se conserva `administrador`** o lo absorbe `agente_catering` (recepción = intención
  `fuera_alcance`/ayuda)? *Rec: absorber (menos piezas), salvo que se prefiera aparte.*
- **D4 · Store a PostgreSQL:** ✅ **RESUELTA y aplicada** (Hito 2): `src/memoria/bd.py`,
  `src/config/almacen.py` y `src/catalogo/bd_catalogo.py` con el patrón PostgreSQL+InMem.
- **D5 · GraphRAG · ¿backend?** (a) networkx/Postgres (aislado, simple) **vs.** (b) el Neo4j que ya corre
  en la VPS (otra dependencia compartida). *Rec: (a) por aislamiento.*
- **D6 · Nombres de aislamiento:** ✅ **RESUELTA: `tfc2-*`** (servicios, `/etc/tfc2.env`, rol/base PG
  `tfc2`, índice Redis `tfc2_catering_rag`), con los sitios bajo la marca `sabores`. Ya desplegado.
- **D7 · Usuarios:** no se copió el store de usuarios (sin SQLite); las cuentas se **recrean** de
  `WEB_USUARIOS`/`CLAVE_INICIAL`. ¿OK o migrar hashes a PostgreSQL?
- **D8 · `.env` LOCAL sigue siendo el de `tarea_2_curso_2`** ⚠️ **ABIERTA Y ACTIVA.** Tiene
  `A2A_BASE=:2025`, los **9** agentes (con los 5 podados) en `A2A_GRAFOS_LOCALES`, y
  `8796/8797/8798`. Es decir: **sobrescribe los defaults ya corregidos** y apunta el entorno local a
  la instancia de `tarea_2_curso_2` (colisión de puertos si ambos corren). Hay que ajustar lo **NO
  secreto** (puertos → `882x`, `A2A_BASE` → `:2027`, `A2A_GRAFOS_LOCALES` → los 4 conservados, DSN →
  `tfc2`) **manteniendo intactos** los valores secretos. El `.env` está gitignored → no entra por PR, pero
  el **cómo** sí: guía [`deploy/ENTORNO-LOCAL-MAC.md`](../deploy/ENTORNO-LOCAL-MAC.md) y script
  [`deploy/localizar_env_mac.sh`](../deploy/localizar_env_mac.sh) (`bash deploy/localizar_env_mac.sh`).

## D. Infra / hardening (heredado, aún aplica)

- **Durabilidad de los hilos de los AGENTES (no solo el principal).** Los agentes corren bajo
  `langgraph dev` (`langgraph-api`), cuya persistencia de hilos es **en memoria** (runtime `inmem`). La
  durabilidad real de esos hilos requeriría `langgraph up` (Docker). Evaluar si se justifica.
- **Hardening de PostgreSQL.** Como la instancia es **compartida de producción**, no se reconfigura; el
  cuidado es usar solo el rol/base `tfc2` con `timeout` corto y no tocar DBs ajenas.
- **Meteorología: índices adicionales.** UV, calidad del aire y alertas (Open-Meteo los ofrece sin key),
  y los dos campos extra (`precipitation_probability_max`, `wind_speed_10m_max`) que necesitan las reglas
  de viento/lluvia (PROPUESTA §3.5).
