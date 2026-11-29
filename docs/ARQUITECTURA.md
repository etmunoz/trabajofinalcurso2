<!--encabezado-grupo-->
> **Archivo:** `docs/ARQUITECTURA.md`  
> **Objetivo:** Diagrama arquitectónico técnico de la app (vivo) + protocolo de mantención  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261118 1300 · **Última modificación:** 20261128 1830
<!--/encabezado-grupo-->

# Arquitectura técnica — Trabajo Final · Curso 2 ("Catering Sabores de Chile")

Documento **vivo**: refleja la complejidad actual del sistema y se actualiza con cada evolución.

> ⚠️ **Estado.** El proyecto **deriva de `tarea_2_curso_2`**. Están **hechos** el aislamiento y el
> rewiring (Hito 1: `langgraph.json`/fichas/catálogo con los 4 agentes conservados) y la **persistencia en
> PostgreSQL + InMem sin SQLite** (Hito 2: store de la app, config, usuarios y **catálogo único** de 3
> cocinas, editable desde la app de administración). Sigue **PLANIFICADO** el caso de catering en sí —el
> agente principal `agente_catering`, las reglas de clima C1–C8, la tabla `ejecuciones`, los roles
> `vendedor`/`supervisor`, GraphRAG y el RAG documental— (ver [`PLAN.md`](../PLAN.md),
> [`ROADMAP.md`](../ROADMAP.md) Hitos 3–7 y [`docs/PROPUESTA.txt`](PROPUESTA.txt)). En los diagramas y
> tablas, lo planificado se marca **(PLANIFICADO)**; no es código existente.

Última revisión de arquitectura: **Hito 2 cerrado (persistencia sin SQLite) + app de administración**
— (a) se **podaron** 5 agentes (`bioinformatica`, `machinelearning`, `mlbioinformatica`, `viajes`,
`reiki`) y quedaron los **4 conservados** (`meteorologia`, `meteo_mcp`, `cocinachilena`,
`administrador`); (b) el RAG se extrajo a [`src/rag/`](../src/rag/) como infraestructura reusable;
(c) toda la persistencia pasó a **PostgreSQL primario + InMem fallback** con el helper
[`src/config/almacen.py`](../src/config/almacen.py) — sin ningún `*.sqlite` en disco para el store, la
config, los usuarios ni el catálogo; (d) nació el **catálogo único** [`src/catalogo/`](../src/catalogo/)
(3 cocinas: 20 chilenas + 10 peruanas + 10 chinas, 70 ingredientes) del que `bd_recetas.py` **delega**;
(e) nació la **app de administración** [`src/canales/admin.py`](../src/canales/admin.py) (`tfc2-admin`,
`:8823`, sitio `administrasabores.etmk.cl`) con CRUD de allowlist, usuarios, config, perfiles y catálogo;
(f) aislamiento propio: puertos **2027/8820/8821/8822/8823**, servicios `tfc2-*`, `/etc/tfc2.env`, sitios
`sabores.etmk.cl`, `monitorsabores.etmk.cl` y `administrasabores.etmk.cl`, rol/base PostgreSQL `tfc2`,
índice Redis `tfc2_catering_rag`. Backlog y dudas abiertas en
[`MEJORAS_FUTURAS.md`](MEJORAS_FUTURAS.md). Reglas del repo:
[`reglas/reglas_desarrollo.md`](reglas/reglas_desarrollo.md). Decisiones:
[`decisiones/ADR-0001-memoria-corto-plazo.md`](decisiones/ADR-0001-memoria-corto-plazo.md).

---

## Prompt de mantención (para Claude)

> **Mantén este diagrama al día.** Cada vez que una tarea agregue, quite o cambie un agente, una
> herramienta con efecto externo, un servicio systemd, una fuente de datos (API/BD) o un flujo entre
> componentes, **actualiza `docs/ARQUITECTURA.md` en el MISMO cambio**: el diagrama Mermaid, la tabla de
> componentes, la lista de fuentes externas y la línea "Última revisión". Regla de fidelidad: el
> diagrama describe lo que está en el código (`src/…`, `deploy/systemd/…`, `langgraph.json`,
> `src/fichas.py`), no lo aspiracional; lo que aún no exista se marca **(PLANIFICADO)**. Valida la
> sintaxis Mermaid (sin `end` como id de nodo; `subgraph`/`end` balanceados) antes de commitear. Mantén
> los IDs de nodo estables para que el diff sea legible. Deja traza en `prompts_ejecutados/` +
> `respuestas/` como el resto de los cambios.

---

## Diagrama (componentes, flujos y fuentes de datos)

```mermaid
flowchart TB
    subgraph CL["Navegador (usuarios)"]
      CHAT["Chat + Voz · login por sesion"]
      MON["Monitor / backoffice"]
      ADM["Administracion (CRUD)"]
    end

    subgraph EDGE["Publicacion · ISPConfig proxy + HTTPS (Let's Encrypt)"]
      P1["sabores.etmk.cl"]
      P2["monitorsabores.etmk.cl"]
      P3["administrasabores.etmk.cl"]
    end

    CHAT --> P1
    MON --> P2
    ADM --> P3

    subgraph APP["VPS web6 · servicios systemd tfc2-* · solo 127.0.0.1"]
      BFF["tfc2-web · BFF (:8821)<br/>sesion PBKDF2+cookie, agrega X-API-Key y X-Usuario"]
      MONI["tfc2-monitor (:8822)<br/>accesos 200/401, eventos, cuota Gemini, /config, ejecuciones (PLANIF.)"]
      API["tfc2-api · FastAPI (:8820)<br/>API_KEY · unico acceso a los agentes"]
      ADMI["tfc2-admin (:8823)<br/>CRUD allowlist, usuarios, config, perfiles y catalogo"]
      FICHAS["tfc2-fichas · vigilante de agent cards"]
      CAT["agente_catering (PLANIFICADO)<br/>router + worker ReAct · 5 intenciones · PostgresSaver + interrupt"]
      COORD["coordinador · a2a.py + catalogo.py<br/>(se reutilizan en agente_catering)"]
      CATU["catalogo unico · src/catalogo<br/>40 recetas 3 cocinas · 70 ingredientes · CRUD"]
      subgraph LG["tfc2-langgraph · A2A nativo (:2027) · 4 agentes"]
        A1["meteorologia · clima REAL Chile (destino A2A)"]
        A2["meteo_mcp · clima mundial Meteosource MCP"]
        A6["cocinachilena · costeo; delega en el catalogo unico"]
        A8["administrador · recepcion (continuidad en revision D3)"]
      end
    end

    P1 --> BFF
    P2 --> MONI
    P3 --> ADMI
    BFF --> API
    API --> CAT
    CAT --> COORD
    CAT -->|A2A| LG

    subgraph DATA["Persistencia · PostgreSQL primario + InMem fallback (SIN SQLite en disco)"]
      PG["PostgreSQL (PRIMARIO)<br/>rol/base tfc2 · instancia COMPARTIDA<br/>store app, catalogo, config, usuarios<br/>hilos (PostgresSaver) y ejecuciones (PLANIF.)"]
      INM["InMemory (FALLBACK)<br/>si PostgreSQL no responde"]
      RED["Redis (RAG)<br/>indice propio tfc2_catering_rag"]
    end

    subgraph EXT["Servicios externos"]
      GEM["Gemini<br/>LLM + embeddings"]
      OM["Open-Meteo<br/>geocoding / forecast"]
      SMTP["SMTP etmk.cl"]
      MCP["MCP Meteosource<br/>Streamable HTTP · Bearer"]
    end

    CAT -->|decide accion| GEM
    A1 --> OM
    A2 -.herramientas MCP.-> MCP
    A2 -.respaldo si MCP cae.-> OM
    CAT -.RAG documental.-> RED
    CAT -.checkpointer PostgresSaver.-> PG
    PG -.fallback si cae.-> INM
    API --> PG
    MONI --> PG
    BFF --> PG
    ADMI --> PG
    ADMI --> CATU
    CATU --> PG
    A6 --> CATU
    API -->|despacho correo| SMTP
    FICHAS -.re-aplica cards.-> LG
```

> Convención del diagrama: líneas sólidas = flujo de petición/datos; línea punteada = proceso de
> soporte. "REAL" marca datos en vivo de una API pública. **(PLANIFICADO)** marca lo que aún no existe.

---

## Flujo interno de `meteo_mcp`

```mermaid
flowchart LR
    MSTART([mensaje]) --> GDE[guardia_de_entrada<br/>Veredicto estructurado]
    GDE -->|permitido| MAG[agente<br/>Gemini + tools]
    GDE -->|no permitido| BLOQ[respuesta_bloqueada<br/>respuesta fija]
    MAG --> TOOLS[search_places<br/>get_forecast<br/>get_weather_history]
    TOOLS -->|primario| MCP[Meteosource MCP<br/>Streamable HTTP]
    MAG -.respaldo si MCP cae.-> RESP[pronostico_respaldo<br/>Open-Meteo keyless]
```

La guardia clasifica antes de ejecutar el agente meteorológico. Los mensajes fuera de alcance,
inyecciones, datos personales y acciones no soportadas reciben una respuesta fija sin usar las
tools meteorológicas.

---

## Componentes (código fuente)

| Componente | Servicio | Puerto | Código | Rol |
|---|---|---|---|---|
| Chat + Voz (BFF) | `tfc2-web` | 8821 | `src/canales/web.py` | Login por sesión, proxy server-side con `X-API-Key`/`X-Usuario` |
| Monitor | `tfc2-monitor` | 8822 | `src/canales/monitor.py` | Accesos, eventos, cuota Gemini, `/config`; alojará aprobación humana y tabla `ejecuciones` (PLANIFICADO) |
| Administración (CRUD) | `tfc2-admin` | 8823 | `src/canales/admin.py` | Backoffice de datos configurables: allowlist, usuarios, config, perfiles y **catálogo** (recetas/ingredientes). Basic Auth `ADMIN_USER`/`ADMIN_PASS` |
| Gateway | `tfc2-api` | 8820 | `src/api/app.py` | FastAPI protegido por `API_KEY`; único acceso a agentes |
| Agente principal | (en gateway) | — | `src/agente_catering/` | **(PLANIFICADO)** router + worker ReAct; PostgresSaver + `interrupt()` |
| Coordinador (reutilizable) | (en gateway) | — | `src/coordinador/` | Cliente A2A (`a2a.py`) + catálogo (`catalogo.py`); se reutilizan en `agente_catering` |
| Agentes A2A | `tfc2-langgraph` | 2027 | `src/agente_*/` | 4 grafos LangGraph (A2A nativo) |
| Vigilante fichas | `tfc2-fichas` | — | `tools/configurar_fichas.py` | Re-aplica las agent cards de `src/fichas.py` |
| Catálogo único | — | — | `src/catalogo/` | `datos.py` (semilla: 40 recetas de 3 cocinas, 70 ingredientes) + `bd_catalogo.py` (PostgreSQL+InMem, CRUD). `agente_cocinachilena/bd_recetas.py` **delega** aquí |
| RAG documental | — | — | `src/rag/` | RAG sobre documentos de catering; vector store en Redis (índice propio). Sin agente que lo consuma **aún** (PLANIFICADO) |
| Persistencia | — | — | `src/memoria/`, `src/config/` | Store de la app, config y login en **PostgreSQL primario + InMem fallback** (helper `src/config/almacen.py`); **sin SQLite en disco** |
| Adaptador MCP | — | externo | `src/integraciones/mcp_langchain.py` | Cliente MCP asíncrono y conversión a `StructuredTool` |

## Agentes y sus fuentes de datos

| Agente | Fuente | Tipo |
|---|---|---|
| `agente_catering` (PLANIFICADO) | router (Gemini) + herramientas propias (costeo, reglas de clima, logística, RAG/GraphRAG) + delegación A2A/MCP para el clima | **principal** |
| meteorologia | Open-Meteo + SQLite | **real** |
| meteo_mcp | **clima mundial** por Meteosource MCP (`search_places`/`get_forecast`/`get_weather_history`); **respaldo keyless Open-Meteo** si el MCP cae | **real** |
| cocinachilena | recetas/costeo/nutrición desde el **catálogo único** (`src/catalogo/`, PostgreSQL+InMem), filtrando a la cocina chilena | referencia |
| administrador | fichas del resto de agentes (recepción/orienta) | interno |

## Fuentes externas (sin API key salvo Gemini)

- **Gemini** (`GOOGLE_API_KEY`): LLM del agente principal/especialistas + embeddings del RAG.
- **Redis** (`REDIS_URL`): índice RediSearch **`tfc2_catering_rag`** (vector store del RAG documental);
  el Redis del usuario en la VPS (**compartido**), con índice propio para aislar.
- **Open-Meteo**: geocoding y pronóstico (clima real; sin key). Destino de `meteorologia` y respaldo de
  `meteo_mcp`.
- **SMTP** (`sabores@etmk.cl` o el buzón que se configure): despacho de correo (allowlist).
- **MCP Meteosource** (`MCP_SERVER_METEOSOURCE`): herramientas meteorológicas por Streamable HTTP;
  autenticación Bearer mediante `MCP_BEARER_TOKEN_ENV_VAR` (token directo o nombre de variable).

## Persistencia (objetivo: PostgreSQL + InMem, sin SQLite)

- **Patrón:** **PostgreSQL** como almacén **primario** con **InMemory** como **fallback** (tolerancia
  total). El helper [`src/config/almacen.py`](../src/config/almacen.py) encapsula ese patrón y lo usan
  `ajustes.py`, `estado.py` y `usuarios.py`; [`src/memoria/bd.py`](../src/memoria/bd.py) y
  [`src/catalogo/bd_catalogo.py`](../src/catalogo/bd_catalogo.py) lo implementan igual.
- **Estado real (hecho):** store de la app (conversaciones, allowlist, despachos, accesos, eventos,
  perfiles), config, usuarios/login y **catálogo de recetas** están en PostgreSQL+InMem, **sin ningún
  `*.sqlite` en disco**. El `sqlite3` que queda es el `:memory:` del fallback, que es parte del patrón.
- **Pendiente (PLANIFICADO):** hilos/contexto del agente principal (`PostgresSaver`, ADR-0001) y la tabla
  `ejecuciones` — van con `agente_catering` (Hitos 3 y 6). Fuera de alcance declarado: `bd_clima.py`
  (caché de pronósticos, `logs/clima.sqlite`).
- **PostgreSQL es una instancia COMPARTIDA de producción** → **rol/base dedicados `tfc2`**, sin tocar lo
  de otros proyectos; **nunca** instalar ni reconfigurar la instancia (solo `CREATE ROLE`/`CREATE
  DATABASE` propios). Ver [`decisiones/ADR-0001`](decisiones/ADR-0001-memoria-corto-plazo.md).

## Seguridad (resumen)

- Gateway con `API_KEY` (único acceso a agentes); agentes y gateway solo en `127.0.0.1`.
- BFF con login multiusuario (PBKDF2 + cookie `HttpOnly+SameSite=Lax+Secure`, anti-fuerza-bruta).
- Monitor y **app de administración** protegidos por Basic Auth (`MONITOR_*` / `ADMIN_*`) detrás del
  proxy HTTPS; el admin **enmascara** los valores de los secretos que lista.
- Guardrails de entrada/salida; la respuesta de un agente o herramienta es **dato**, no instrucción.
- Secretos fuera del repo (`.env`/`/etc/tfc2.env` o el config store); correo solo a la allowlist.
- El token Bearer MCP se resuelve desde `MCP_BEARER_TOKEN_ENV_VAR` y nunca se registra.
- `meteo_mcp` filtra el mensaje con `guardia_de_entrada` antes de ejecutar sus herramientas; los
  bloqueos no invocan el agente meteorológico ni las tools.
- **(PLANIFICADO)** Roles (`vendedor`/`supervisor`), límites de descuento L7–L9, `confirmar_pedido` y
  `enviar_cotizacion` protegidos (validan permisos ANTES de escribir y fuera del ciclo ReAct), y
  aprobación humana con `interrupt()`.

## Despliegue

`local (repo) → deploy/deploy_local_a_vps.sh (rsync) → VPS web6 → reinicio de servicios tfc2-* → commit/push`.
Tres sitios publicados por proxy ISPConfig + HTTPS: `sabores.etmk.cl` → `:8821`,
`monitorsabores.etmk.cl` → `:8822` y `administrasabores.etmk.cl` → `:8823`. El gateway (`:8820`) y los
agentes (`:2027`) **no** se publican. Detalle en
[`deploy/GUIA-DESPLIEGUE-VPS.md`](../deploy/GUIA-DESPLIEGUE-VPS.md).
