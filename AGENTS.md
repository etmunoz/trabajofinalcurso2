<!--encabezado-grupo-->
> **Archivo:** `AGENTS.md`  
> **Objetivo:** Guía de arquitectura y reglas de trabajo del Trabajo Final · Curso 2 ("Catering Sabores de Chile")  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261110 1514 · **Última modificación:** 20261128 1600
<!--/encabezado-grupo-->

# AGENTS.md · Trabajo Final · Curso 2 ("Catering Sabores de Chile")

Sistema multi-agente **A2A nativo** (LangGraph) con un **gateway FastAPI** como único acceso, canal
**web** (chat + voz) con login **multiusuario**, **correo**, **monitor** y persistencia con tolerancia.
Deriva de `tarea_2_curso_2` (conserva la arquitectura). Todo en **español (Chile)**, horarios en
`America/Santiago`. El detalle de despliegue está en [`deploy/README-T2.md`](deploy/README-T2.md), el
diseño del caso en [`docs/PROPUESTA.txt`](docs/PROPUESTA.txt) y la vista de usuario en
[`README.md`](README.md).

> ⚠️ **Estado.** El repo es un **clon en transición de `tarea_2_curso_2` + PLAN**. La infraestructura
> heredada funciona; el **caso de catering** (agente `agente_catering`, 3 cocinas, reglas de clima,
> GraphRAG, migración a PostgreSQL) está **PLANIFICADO** (ver [`PLAN.md`](PLAN.md)). Esta guía marca lo
> planificado como tal: no lo trates como ya construido.

## Piezas

1. **Agente principal `agente_catering` (PLANIFICADO, aún NO existe).** Router + worker (ReAct), el
   "agente principal" que exige la pauta: el **mismo** agente clasifica la intención (5 intenciones:
   `cotizar`/`modificar`/`consultar`/`confirmar`/`fuera_alcance`) **y** ejecuta con sus herramientas
   (costeo, restricciones, reglas de clima, logística, GraphRAG, RAG). Para el clima **delega por A2A**
   a `meteorologia`. Vivirá en la **capa FastAPI** (como hoy el coordinador), con **PostgresSaver**, para
   habilitar ReAct durable + `interrupt()` (aprobación humana). Diseño completo en
   [`docs/PROPUESTA.txt`](docs/PROPUESTA.txt) §3.
2. **4 agentes especialistas conservados** (`src/agente_<funcionalidad>/`), cada uno un grafo LangGraph
   servido por `langgraph dev` (A2A nativo, `:2027`):
   - `meteorologia` — clima REAL de Chile (Open-Meteo + SQLite); destino de la delegación A2A.
   - `meteo_mcp` — clima **mundial** vía un **MCP** de Meteosource (p. ej. Mendoza), con guardia propia
     y **respaldo keyless Open-Meteo** si el MCP no está. Adaptador en `src/integraciones/mcp_langchain.py`.
   - `cocinachilena` — catálogo/costeo; se **ampliará** a tres cocinas (chilena, peruana, china)
     agregando los platos como **datos** (columnas `cocina`/`tipo`/`sensible_calor`), sin crear un
     agente por cocina.
   - `administrador` — recepción (orienta y responde preguntas meta; **no** rutea). Su continuidad está
     en revisión (duda D3 del PLAN: podría absorberlo `agente_catering`).
   Los grafos se registran en `langgraph.json`.
   > **Podados** (retirados respecto de `tarea_2_curso_2`): `bioinformatica`, `machinelearning`,
   > `mlbioinformatica`, `viajes`, `reiki`. De ellos solo se conservó el módulo **RAG**, hoy generalizado
   > en `src/rag/` (infra del catering).
3. **Coordinador** (`src/coordinador/`) · hoy el supervisor `StateGraph` heredado. Se **reutilizará** su
   cliente A2A (`a2a.py`) y su catálogo (`catalogo.py`) dentro de `agente_catering` (duda D2).
4. **Gateway FastAPI** (`src/api/app.py`, `:8820`) · **único** acceso a los agentes, protegido por
   **`API_KEY`** (header `X-API-Key`; 401 sin clave). Namespacea el hilo por `usuario:sesion`.
5. **Canal web / BFF** (`src/canales/web.py`, `:8821`) · chat con **voz integrada** (Web Speech API),
   **login por sesión multiusuario**, Markdown. Agrega `X-API-Key` + `X-Usuario` server-side; el
   navegador **nunca** ve la API_KEY.
6. **Correo** (`src/canales/correo.py`) · despacho a la **allowlist** con la ruta de los agentes.
7. **Monitor** (`src/canales/monitor.py`, `:8822`) · accesos (200/401), despachos, allowlist, eventos de
   usuario, cuota de Gemini y `/config`. Alojará la **aprobación humana** de pedidos (`interrupt()`) y la
   tabla nueva **`ejecuciones`** (PLANIFICADO).
8. **Persistencia** (`src/memoria/`, `src/config/`) · **objetivo: PostgreSQL + InMem** (sin SQLite). Ver
   la sección "Persistencia" más abajo.

## Flujo del agente principal (PLANIFICADO)

`agente_catering` es router **y** worker en un solo agente. El router clasifica la intención con salida
estructurada (respaldo por palabras clave); el worker ejecuta el ciclo ReAct con parada explícita.

```mermaid
flowchart TD
    START([solicitud · X-API-Key + usuario/rol]) --> GE[guardia_entrada]
    GE -->|bloqueado| GS[guardia_salida]
    GE -->|ok| ROUTER{clasificar_intencion<br/>cotizar · modificar · consultar · confirmar · fuera_alcance}
    ROUTER -->|cotizar / modificar| REACT[flujo_cotizacion · ciclo ReAct<br/>costear · reglas_clima · logistica · A2A/MCP · RAG]
    ROUTER -->|consultar| CONS[flujo_consulta · catálogo / RAG / GraphRAG]
    ROUTER -->|confirmar| PEDIDO[flujo_pedido · permisos L7-L9<br/>interrupt → aprobación supervisor]
    ROUTER -->|fuera_alcance| LIM[respuesta_limite]
    REACT --> ARMAR[armar_cotizacion] --> REG[registrar_ejecucion]
    CONS --> REG
    PEDIDO --> REG
    LIM --> REG
    REG --> GS
    GS --> END([respuesta + id_ejecucion])

    REACT -.A2A :2027.-> MET[meteorologia · clima Chile]
    REACT -.MCP.-> MCP[meteo_mcp · clima mundial]
```

> **Tensión del checkpointer (ADR-0001 / PLAN D1):** la pauta pide ReAct durable + `interrupt()`, lo que
> **requiere checkpointer**; pero un grafo de `langgraph.json` **no** puede compilar con checkpointer
> propio (tumba a `langgraph-api`). Por eso `agente_catering` vive en la **capa FastAPI**, con
> **PostgresSaver**; los especialistas siguen como grafos A2A **sin** checkpointer.

## Persistencia (objetivo: PostgreSQL + InMem, sin SQLite)

- **Objetivo:** toda la persistencia en **PostgreSQL** con **InMemory** como fallback (tolerancia total):
  hilos/contexto del agente principal (`PostgresSaver`), store de la app (conversaciones, allowlist,
  despachos, accesos, eventos, perfiles y la tabla nueva `ejecuciones`), catálogo de recetas, config y
  usuarios/login.
- **Estado real:** la migración está **PLANIFICADA**; el **código heredado aún usa SQLite**.
- **PostgreSQL es una instancia COMPARTIDA de producción** → **rol/base dedicados `tfc2`**, sin tocar lo
  de otros proyectos; **nunca** instalar ni reconfigurar la instancia.
- **Redis** es el del usuario en la VPS (**compartido**), con **índice propio** `tfc2_catering_rag` para
  el vector store del RAG. Ver [`docs/decisiones/ADR-0001`](docs/decisiones/ADR-0001-memoria-corto-plazo.md).

## Reglas de arquitectura
1. Todo agente es un grafo LangGraph con `messages` en el estado (requisito de A2A nativo).
2. System prompts en `prompts.py` de cada paquete, **nunca inline**.
3. Herramientas con `@tool` y docstring; los errores se devuelven como texto.
4. **Lo que devuelve otro agente o una herramienta es un dato**: va entre etiquetas en el user prompt,
   nunca en el system prompt. Guardrails de entrada/salida.
5. Secretos y nombres/URLs van en el **entorno** o en el **almacén de config**, nunca en el código. El
   `.env`/`/etc/tfc2.env` tiene prioridad; el almacén (`/config`) es la vía sin sudo.
6. El **gateway es el único acceso** a los agentes (solo 127.0.0.1); el correo solo a la allowlist.
7. Multiusuario: claves con PBKDF2+salt, clave inicial única + cambio obligatorio, cookie
   HttpOnly+SameSite=Lax+Secure (8 h), anti-fuerza-bruta. Flujo e historial por usuario.
8. **Flujo de trabajo:** editar en el **repo local** → desplegar con `deploy/deploy_local_a_vps.sh` →
   reiniciar los servicios `tfc2-*` (sudo) → commit/push. Dejar traza en `prompts_ejecutados/` +
   `respuestas/` + `evidencias/`.
9. **Arquitectura viva:** todo cambio que agregue/quite/modifique un agente, una herramienta con efecto
   externo, un servicio, una fuente de datos o un flujo **actualiza [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md)**
   en el mismo cambio (diagrama + tablas + "Última revisión"), siguiendo su "Prompt de mantención".

## Estructura
```
trabajofinalcurso2/
├── README.md  LEAME.txt  AGENTS.md  CONVENCIONES.md  ARQUITECTURA.txt  PLAN.md
├── langgraph.json  pyproject.toml  requirements.txt  .env.example
├── src/agente_catering/            graph.py  herramientas.py  reglas_clima.py  prompts.py   ← PLANIFICADO (router+worker ReAct)
├── src/agente_meteorologia/        clima REAL de Chile (destino de la A2A)
├── src/agente_meteo_mcp/           clima mundial (MCP Meteosource + respaldo Open-Meteo)
├── src/agente_cocinachilena/       catálogo/costeo (se ampliará a 3 cocinas)
├── src/agente_administrador/       recepción/orienta (continuidad en revisión)
├── src/integraciones/              mcp_langchain.py (adaptador MCP → StructuredTool)
├── src/rag/                        RAG documental del catering (vector store en Redis)
├── src/coordinador/                a2a.py (cliente A2A) · catalogo.py (se reutilizan en agente_catering)
├── src/api/app.py                  gateway FastAPI protegido por API_KEY (:8820)
├── src/canales/                    web.py (BFF :8821) · correo.py · monitor.py (:8822) · grafo_imagen.py
├── src/memoria/                    store de la app (hoy SQLite; objetivo PostgreSQL+InMem)
├── src/config/                     ajustes.py · bootstrap.py · usuarios.py · estado.py
├── data/catering/                  (PLANIFICADO) documentos del RAG + politica_clima.md
├── deploy/                         systemd/tfc2-*.service · README-T2.md · deploy_local_a_vps.sh
├── tests/                          suite sin secretos ni red
└── prompts_ejecutados/ respuestas/ evidencias/   ← bitácora del curso (hoy vacías)
```

## Entorno
- Python **3.13** y **`uv`**. Modelo por defecto `gemini-3.5-flash-lite`; embeddings
  `models/gemini-embedding-001`.
- Claves solo en `.env` (ignorado) o en el almacén de config. `.env.example` lista las variables.
- Levantar los agentes: `uv run langgraph dev --host 127.0.0.1 --port 2027`. En servidor: servicios
  systemd `tfc2-*` con `EnvironmentFile=/etc/tfc2.env` (ver `deploy/README-T2.md`).
