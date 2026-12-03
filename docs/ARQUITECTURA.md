<!--encabezado-grupo-->
> **Archivo:** `docs/ARQUITECTURA.md`  
> **Objetivo:** Diagrama arquitectónico técnico de la app (vivo) + protocolo de mantención  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261118 1300 · **Última modificación:** 20261203
<!--/encabezado-grupo-->

# Arquitectura técnica — Trabajo Final · Curso 2 ("Catering Sabores de Chile")

Documento **vivo**: refleja la complejidad actual del sistema y se actualiza con cada evolución.

> **Estado (2026-12-01): todo lo de este diagrama está DESPLEGADO Y OPERATIVO.** No hay nada
> aspiracional acá. Hitos 0–8: aislamiento, persistencia PostgreSQL+InMem y el caso de catering
> completo — agente principal `agente_catering` (router + worker ReAct), delegación A2A del clima
> con reglas C1–C8, roles `vendedor`/`supervisor` con L7–L9, resiliencia, registro `ejecuciones`,
> memoria persistente, MCP (por el **servidor propio**), RAG documental, GraphRAG, aprobación
> humana, correo a la allowlist y **dos fuentes de pronóstico**. Todo en `main` y en la VPS.
>
> Comprobado **llamando al sistema**, no leyendo el código:
> [`evidencias/entrega/estado_operativo_20261201.txt`](../evidencias/entrega/estado_operativo_20261201.txt).
>
> **La excepción, explícita:** el **MCP de Meteosource** **no entrega datos**, su clave está
> rechazada. El camino MCP funciona por el servidor propio, y la degradación se ve en la traza
> (ADR-0002).
>
> El **canal de voz** (`:8821/voz`) dejó de ser excepción el 2026-12-02: hay cuatro grabaciones con
> fotogramas y transcripciones ([registro 0039](../evidencias/0039-canal-de-voz/EVIDENCIAS.md)), que
> además destaparon cuatro defectos —Markdown leído en voz alta, «$» pronunciado «dólares», el id de
> ejecución recitado y la comuna «Pirque Y»—, los cuatro corregidos y en servicio.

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
      MONI["tfc2-monitor (:8822)<br/>ejecuciones, pedidos pendientes (Aprobar/Rechazar), accesos 200/401, cuota Gemini, /config"]
      API["tfc2-api · FastAPI (:8820)<br/>API_KEY · unico acceso a los agentes"]
      ADMI["tfc2-admin (:8823)<br/>CRUD allowlist, usuarios, config, perfiles y catalogo"]
      FICHAS["tfc2-fichas · vigilante de agent cards"]
      MCPS["tfc2-mcp (:8824)<br/>servidor MCP propio sobre Open-Meteo (sin clave)"]
      CAT["agente_catering<br/>router + worker ReAct (parada P1-P4) · 5 intenciones<br/>PostgresSaver + interrupt · registro ejecuciones"]
      COORD["coordinador · a2a.py + catalogo.py + guardrails<br/>(reutilizados por agente_catering)"]
      GRA["GraphRAG · tabla grafo_aristas<br/>Receta-Ingrediente-Alergeno-Proveedor-Calor"]
      CATU["catalogo unico · src/catalogo<br/>40 recetas 3 cocinas · 70 ingredientes · CRUD"]
      subgraph LG["tfc2-langgraph · A2A nativo (:2027) · 4 agentes"]
        A1["meteorologia · clima REAL Chile (destino A2A)"]
        A2["meteo_mcp · clima mundial por MCP<br/>Meteosource (caido) -> MCP propio -> Open-Meteo"]
        A6["cocinachilena · costeo; delega en el catalogo unico"]
        A8["administrador · recepcion"]
      end
    end

    P1 --> BFF
    P2 --> MONI
    P3 --> ADMI
    BFF --> API
    API --> CAT
    CAT --> COORD
    CAT -->|"A2A: encargo clima JSON"| A1
    CAT -->|"MCP: clima Mendoza"| MCP
    CAT --> CATU
    CAT -.GraphRAG.-> GRA
    GRA --> PG
    MONI -->|"POST /aprobar"| API

    subgraph DATA["Persistencia · PostgreSQL primario + InMem fallback (SIN SQLite en disco)"]
      PG["PostgreSQL (PRIMARIO)<br/>rol/base tfc2 · instancia COMPARTIDA<br/>store app, catalogo, config, usuarios<br/>hilos (PostgresSaver), cotizaciones, ejecuciones, grafo_aristas"]
      INM["InMemory (FALLBACK)<br/>si PostgreSQL no responde"]
      RED["Redis (RAG)<br/>indice propio tfc2_catering_rag"]
    end

    subgraph EXT["Servicios externos"]
      GEM["Gemini<br/>LLM + embeddings"]
      OM["Open-Meteo<br/>geocoding / forecast"]
      MET["MET Norway (api.met.no)<br/>2a fuente, sin clave · ADR-0003"]
      SMTP["SMTP etmk.cl"]
      MCP["MCP Meteosource<br/>Streamable HTTP · Bearer"]
    end

    CAT -->|decide accion| GEM
    A1 -->|1 fuentes.py| OM
    A1 -.2 si Open-Meteo cae.-> MET
    A2 -.herramientas MCP.-> MCP
    CAT -.1 MCP Meteosource.-> MCP
    CAT -.2 MCP propio si cae.-> MCPS
    MCPS -->|fuentes.py| OM
    MCPS -.respaldo.-> MET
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
> soporte. "REAL" marca datos en vivo de una API pública.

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
| Monitor | `tfc2-monitor` | 8822 | `src/canales/monitor.py` | **Solo observa** (registro 0036): registro `ejecuciones`, línea de tiempo por paso, lentitud p50/p95, salud de los servicios externos, auditoría, cotizaciones y pedidos pendientes **en lectura**. Aprobar y rotar secretos se fueron a la administración; `/aprobar` y `/config` responden **410** con el enlace |
| Administración (CRUD) | `tfc2-admin` | 8823 | `src/canales/admin.py` | Backoffice de datos configurables: allowlist, usuarios, config, perfiles y **catálogo** (recetas/ingredientes). Basic Auth `ADMIN_USER`/`ADMIN_PASS` |
| Gateway | `tfc2-api` | 8820 | `src/api/app.py` | FastAPI protegido por `API_KEY`; único acceso a agentes. `POST /consulta` → `agente_catering` (devuelve `id_ejecucion`); `POST /aprobar` (supervisor); `GET /ejecuciones[/{id}]`, `GET /cotizaciones/{id}` (dueño o supervisor) |
| Agente principal | (en gateway) | — | `src/agente_catering/` | Router + worker ReAct (`graph.py`), reglas puras L1–L8/C1–C8 (`reglas.py`), herramientas (`herramientas.py`), clima A2A/MCP (`clima.py`), registro (`registro.py`), aprobación `interrupt()` (`aprobacion.py`), GraphRAG (`grafo.py`), eval (`evaluacion.py`) |
| Coordinador (reutilizable) | (en gateway) | — | `src/coordinador/` | Supervisor heredado (ya no es la entrada, D2); su cliente A2A, catálogo y guardrails los usa `agente_catering` |
| Agentes A2A | `tfc2-langgraph` | 2027 | `src/agente_*/` | 4 grafos LangGraph (A2A nativo) |
| Vigilante fichas | `tfc2-fichas` | — | `tools/configurar_fichas.py` | Re-aplica las agent cards de `src/fichas.py` |
| Catálogo único | — | — | `src/catalogo/` | `datos.py` (semilla: 40 recetas de 3 cocinas, 70 ingredientes) + `bd_catalogo.py` (PostgreSQL+InMem, CRUD). `agente_cocinachilena/bd_recetas.py` **delega** aquí |
| RAG documental | — | — | `src/rag/` | RAG sobre `data/catering/` (recetas + políticas de clima, contrato y manipulación); vector store en Redis (índice propio). Lo consume `buscar_documentos`. Carga: `tools/cargar_catering.py` |
| Persistencia | — | — | `src/memoria/`, `src/config/` | Store de la app, config y login en **PostgreSQL primario + InMem fallback** (helper `src/config/almacen.py`); **sin SQLite en disco** |
| Adaptador MCP (cliente) | — | externo | `src/integraciones/mcp_langchain.py` | Cliente MCP asíncrono y conversión a `StructuredTool` |
| **Servidor MCP propio** | `tfc2-mcp` | 8824 | `src/integraciones/mcp_servidor_meteo.py` | Clima mundial sobre **Open-Meteo**, sin clave de terceros. Respaldo del MCP de Meteosource (ADR-0002) |

## Agentes y sus fuentes de datos

| Agente | Fuente | Tipo |
|---|---|---|
| `agente_catering` | router (Gemini, respaldo por palabras clave) + herramientas propias (costeo, reglas de clima, logística, RAG/GraphRAG) + delegación **A2A** a `meteorologia` (Chile) o **MCP** (Mendoza, cadena del ADR-0002) | **principal** |
| meteorologia | Pronóstico por `fuentes.py` (**Open-Meteo → MET Norway**, ADR-0003) + bitácora local de verificación en `logs/clima.sqlite` | **real** |
| meteo_mcp | **clima mundial** por MCP (`search_places`/`get_forecast`/`get_weather_history`); si el MCP externo cae, **servidor MCP propio** y luego Open-Meteo directo | **real** |
| cocinachilena | recetas/costeo/nutrición desde el **catálogo único** (`src/catalogo/`, PostgreSQL+InMem), filtrando a la cocina chilena | referencia |
| administrador | fichas del resto de agentes (recepción/orienta) | interno |

## Fuentes externas (sin API key salvo Gemini)

- **Gemini** (`GOOGLE_API_KEY`): LLM del agente principal/especialistas + embeddings del RAG.
- **Redis** (`REDIS_URL`): índice RediSearch **`tfc2_catering_rag`** (vector store del RAG documental);
  el Redis del usuario en la VPS (**compartido**), con índice propio para aislar.
- **Open-Meteo**: geocoding y pronóstico (clima real; sin key). **Primera** fuente de la cadena.
- **Observabilidad** (ADR-0005): `src/observabilidad/traza.py` con las tablas `pasos`,
  `externos` y `auditoria`; el visor son las vistas de `src/canales/vistas_traza.py`, servidas por
  el monitor en `/ejecuciones`, `/ejecucion`, `/lentitud`, `/externos` y `/auditoria`.
  Ver [ADR-0005](decisiones/ADR-0005-observabilidad.md).
- **Usuarios de los tres sitios**: una **sola tabla** `usuarios` (PostgreSQL+InMem), con roles
  `admin` / `supervisor` / `user`; la maquinaria de sesión compartida está en
  [`src/canales/sesion.py`](../src/canales/sesion.py). Ver [ADR-0004](decisiones/ADR-0004-usuarios-unicos.md).
- **MET Norway** (`api.met.no`, `METNO_USER_AGENT`): **respaldo** del pronóstico, sin clave. Todo el
  clima pasa por `src/agente_meteorologia/fuentes.py`, que elige la fuente y la deja registrada.
  Ver [ADR-0003](decisiones/ADR-0003-respaldo-de-pronostico.md).
- **SMTP** (`sabores@etmk.cl` o el buzón que se configure): despacho de correo (allowlist).
- **MCP Meteosource** (`MCP_SERVER_METEOSOURCE`): herramientas meteorológicas por Streamable HTTP;
  autenticación Bearer mediante `MCP_BEARER_TOKEN_ENV_VAR` (token directo o nombre de variable).
  **Primera capa** de la cadena MCP; si su clave cae, el respaldo es el servidor propio.
- **Servidor MCP propio** (`MCP_SERVER_METEO`, `tfc2-mcp` en `:8824`): mismo protocolo, sobre
  Open-Meteo y **sin clave**. Entrega además `prob_lluvia` y `viento_kmh`, que Meteosource no daba
  y que necesitan las reglas C1/C2/C6. Ver [ADR-0002](decisiones/ADR-0002-servidor-mcp-propio.md).

## Persistencia (objetivo: PostgreSQL + InMem, sin SQLite)

- **Patrón:** **PostgreSQL** como almacén **primario** con **InMemory** como **fallback** (tolerancia
  total). El helper [`src/config/almacen.py`](../src/config/almacen.py) encapsula ese patrón y lo usan
  `ajustes.py`, `estado.py` y `usuarios.py`; [`src/memoria/bd.py`](../src/memoria/bd.py) y
  [`src/catalogo/bd_catalogo.py`](../src/catalogo/bd_catalogo.py) lo implementan igual.
- **Estado real (hecho):** store de la app (conversaciones, allowlist, despachos, accesos, eventos,
  perfiles), config, usuarios/login y **catálogo de recetas** están en PostgreSQL+InMem, **sin ningún
  `*.sqlite` en disco**. El `sqlite3` que queda es el `:memory:` del fallback, que es parte del patrón.
- **Agente principal:** hilos con `PostgresSaver` (`src/memoria/checkpointer.py`, ADR-0001; también el hilo
  `aprobacion-<id>` del `interrupt()`), y tablas `cotizaciones`, `ejecuciones` y `grafo_aristas` vía
  `almacen.conn`. Fuera de alcance declarado: `bd_clima.py`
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
- Roles `vendedor`/`supervisor` leídos del store de usuarios (`usuarios.rol_de`; el cliente no los elige).
  `flujo_pedido` aplica L7/L8/L9 **antes** de escribir y fuera del ciclo ReAct; aprobación humana con
  `interrupt()`; `POST /aprobar` exige rol supervisor (403 si no). Control de pertenencia (anti-IDOR): un
  vendedor solo ve y actúa sobre sus cotizaciones y ejecuciones.

## Despliegue

`local (repo) → deploy/deploy_local_a_vps.sh (rsync) → VPS web6 → reinicio de servicios tfc2-* → commit/push`.
Tres sitios publicados por proxy ISPConfig + HTTPS: `sabores.etmk.cl` → `:8821`,
`monitorsabores.etmk.cl` → `:8822` y `administrasabores.etmk.cl` → `:8823`. El gateway (`:8820`) y los
agentes (`:2027`) **no** se publican. Detalle en
[`deploy/GUIA-DESPLIEGUE-VPS.md`](../deploy/GUIA-DESPLIEGUE-VPS.md).
