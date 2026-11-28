<!--encabezado-grupo-->
> **Archivo:** `docs/MEJORAS_FUTURAS.md`  
> **Objetivo:** Backlog de mejoras y decisiones pendientes (ampliaciones de la pauta + dudas abiertas)  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261118 1320 · **Última modificación:** 20261128 1600
<!--/encabezado-grupo-->

# Mejoras futuras (backlog)

Ideas y trabajo acordado pero **no implementado** aún. Este proyecto **deriva de `tarea_2_curso_2`** y
hoy es un **clon en transición + PLAN**: casi todo el caso de catering está por construir. Al tomar un
ítem, dejar su registro en `prompts_ejecutados/` + `respuestas/` y actualizar
[`ARQUITECTURA.md`](ARQUITECTURA.md). Fuentes: [`PLAN.md`](../PLAN.md) §7–§9 y
[`docs/PROPUESTA.txt`](PROPUESTA.txt) §6–§8.

## A. Rewiring del clon (primera tarea de construcción, PLAN §3)

Antes de construir el caso hay que terminar de **aislar el clon** respecto de `tarea_2_curso_2`:

- `langgraph.json` → dejar solo los agentes conservados (`meteorologia`, `cocinachilena`,
  `administrador`, `meteo_mcp`) + `agente_catering` cuando exista. **Hoy aún lista los 5 podados.**
- `src/fichas.py` → quitar las fichas de los 5 agentes podados.
- `src/coordinador/catalogo.py` → `A2A_GRAFOS_LOCALES` por defecto a los conservados.
- Tests → quitar/ajustar los que dependían de agentes podados (p. ej. el que asume 9 fichas y usa
  `viajes`); dejar la suite verde.
- `tools/` que referencian agentes podados → ajustar o retirar.

## B. Ampliaciones de la pauta (apuntan a 7,0 · PROPUESTA §7)

Objetivo: base 3,0 (nota 4,0) + **+3,0** en ampliaciones (con 0,5 de reserva).

1. **GraphRAG (+1,0).** Grafo Receta–Cocina–Ingrediente–Alérgeno–Proveedor–Temporada–Calor; carga desde
   el catálogo; herramienta `buscar_grafo`. Backend por decidir (ver duda D5). Evidencia: recorrido +
   respuesta que lo cita.
2. **RAG documental (+0,5).** Documentos en `data/catering/` (política de clima, condiciones del
   contrato, manipulación de alimentos, ficha por cocina) sobre [`src/rag/`](../src/rag/) con **índice
   propio `tfc2_catering_rag`** en Redis. Evidencia: pregunta → fragmentos + fuente → respuesta citada.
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

- **D1 · ¿Dónde vive `agente_catering`?** Capa FastAPI con `PostgresSaver` (habilita ReAct durable +
  `interrupt` + memoria) **vs.** grafo en `langgraph.json` (sin checkpointer). *Rec: FastAPI.*
- **D2 · ¿Se retira el `coordinador` como entrada** y se reutiliza su `a2a.py`/`catalogo.py` dentro de
  `agente_catering`? *Rec: sí; la entrada del gateway pasa a `agente_catering`.*
- **D3 · ¿Se conserva `administrador`** o lo absorbe `agente_catering` (recepción = intención
  `fuera_alcance`/ayuda)? *Rec: absorber (menos piezas), salvo que se prefiera aparte.*
- **D4 · Store a PostgreSQL:** ¿reutilizar el `src/memoria/bd.py` Postgres+InMem ya hecho en otro
  proyecto como base para migrar? *Rec: sí.*
- **D5 · GraphRAG · ¿backend?** (a) networkx/Postgres (aislado, simple) **vs.** (b) el Neo4j que ya corre
  en la VPS (otra dependencia compartida). *Rec: (a) por aislamiento.*
- **D6 · Nombres de aislamiento:** servicios `tfc2-*`, `/etc/tfc2.env`, rol/base PG `tfc2`, índice Redis
  `tfc2_catering_rag` (vs. la marca `sabores`). *Confirmar.*
- **D7 · Usuarios:** no se copió el store de usuarios (sin SQLite); las cuentas se **recrean** de
  `WEB_USUARIOS`/`CLAVE_INICIAL`. ¿OK o migrar hashes a PostgreSQL?
- **D8 · `.env` copiado es de `tarea_2_curso_2`:** hay que ajustar lo **NO secreto** (puertos → 882x, DSN
  → `tfc2`, índice → `tfc2_catering_rag`, `A2A_GRAFOS_LOCALES` → conservados) **manteniendo** los valores
  secretos.

## D. Infra / hardening (heredado, aún aplica)

- **Durabilidad de los hilos de los AGENTES (no solo el principal).** Los agentes corren bajo
  `langgraph dev` (`langgraph-api`), cuya persistencia de hilos es **en memoria** (runtime `inmem`). La
  durabilidad real de esos hilos requeriría `langgraph up` (Docker). Evaluar si se justifica.
- **Hardening de PostgreSQL.** Como la instancia es **compartida de producción**, no se reconfigura; el
  cuidado es usar solo el rol/base `tfc2` con `timeout` corto y no tocar DBs ajenas.
- **Meteorología: índices adicionales.** UV, calidad del aire y alertas (Open-Meteo los ofrece sin key),
  y los dos campos extra (`precipitation_probability_max`, `wind_speed_10m_max`) que necesitan las reglas
  de viento/lluvia (PROPUESTA §3.5).
