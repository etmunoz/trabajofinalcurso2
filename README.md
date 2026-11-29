<!--encabezado-grupo-->
> **Archivo:** `README.md`  
> **Objetivo:** Trabajo Final · Curso 2 ("Catering Sabores de Chile") — qué es, arquitectura, cómo correr local y probar  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261110 1514 · **Última modificación:** 20261128 1830
<!--/encabezado-grupo-->

# Trabajo Final · Curso 2 — "Catering Sabores de Chile"

Sistema **multiagente A2A** para **cotizar eventos de catering**. Deriva de `tarea_2_curso_2`
(conserva toda su arquitectura) y la reorienta al caso de catering. **Todo en español (Chile)**,
horarios en `America/Santiago`.

> ⚠️ **Estado del repositorio (importante).** Lo que este README marca como **PLANIFICADO** describe
> el diseño, no lo construido. Hoy:
>
> | Hito ([`ROADMAP.md`](ROADMAP.md)) | Estado |
> |---|---|
> | 0 · Separación aislada desde `tarea_2_curso_2` | ✅ hecho |
> | 1 · Rewiring a los 4 agentes conservados + suite verde | ✅ hecho |
> | 2 · Persistencia en **PostgreSQL + InMem, sin SQLite** (store, config, usuarios y **catálogo único** de 3 cocinas) + **app de administración** | ✅ hecho |
> | 3 · Agente principal `agente_catering` (router + worker ReAct) | ⏳ por construir |
> | 4 · Delegación A2A del clima + reglas C1–C8 | ⏳ por construir |
> | 5 · Roles `vendedor`/`supervisor` (L7–L9) + resiliencia | ⏳ por construir |
> | 6 · Registro `ejecuciones` (el despliegue aislado ya está operativo) | ⏳ parcial |
> | 7 · Ampliaciones (GraphRAG, RAG documental, MCP, memoria, control/eval) | ⏳ por construir |
>
> En resumen: **la infraestructura y la persistencia están listas; el caso de catering en sí (el agente
> principal y las reglas de clima) todavía no.**
>
> 📐 **Diseño del caso:** [`docs/PROPUESTA.txt`](docs/PROPUESTA.txt) (v3, acordada con el grupo).  
> 🗺️ **Plan de aislamiento y despliegue:** [`PLAN.md`](PLAN.md) · hoja de ruta: [`ROADMAP.md`](ROADMAP.md).  
> 🏗️ **Arquitectura técnica (viva):** [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md).  
> 📐 **Reglas del repo:** [`docs/reglas/reglas_desarrollo.md`](docs/reglas/reglas_desarrollo.md).  
> 🧭 **Orientación general:** [`LEAME.txt`](LEAME.txt).

## Documentación — dónde está cada cosa

Índice único: qué documento responde qué (así nadie tiene que bucear en `docs/`).

| Si buscas… | Documento |
|---|---|
| **Por dónde empezar** (orden de lectura, límites) | [`AGENTS.md`](AGENTS.md) |
| **Principios del producto** (lo que manda) | [`docs/requerimientos/constitucion.md`](docs/requerimientos/constitucion.md) |
| **Qué debe hacer el sistema** (requisitos con ID, estado) | [`docs/requerimientos/especificacion.md`](docs/requerimientos/especificacion.md) |
| **Diseño del caso** (escenarios, límites L1–L12, reglas de clima) | [`docs/PROPUESTA.txt`](docs/PROPUESTA.txt) · pauta: [`docs/Pauta_tarea_final_Curso_2.pdf`](docs/Pauta_tarea_final_Curso_2.pdf) |
| **Reglas de desarrollo y DoD** (incluye §8.1 recepción de PR) | [`docs/reglas/reglas_desarrollo.md`](docs/reglas/reglas_desarrollo.md) |
| **Arquitectura técnica** | [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md) · decisiones: [`docs/decisiones/`](docs/decisiones/) |
| **Plan y hoja de ruta** | [`PLAN.md`](PLAN.md) · [`ROADMAP.md`](ROADMAP.md) · [`docs/MEJORAS_FUTURAS.md`](docs/MEJORAS_FUTURAS.md) |
| **Desplegar a la VPS** | [`deploy/GUIA-DESPLIEGUE-VPS.md`](deploy/GUIA-DESPLIEGUE-VPS.md) |
| **Correr en tu Mac** | [`deploy/ENTORNO-LOCAL-MAC.md`](deploy/ENTORNO-LOCAL-MAC.md) |
| **Adopción del estándar de ingeniería** | [`docs/adopcion_ingenieria.md`](docs/adopcion_ingenieria.md) |
| **Aprendizajes** | [`docs/APRENDIZAJES.md`](docs/APRENDIZAJES.md) |
| **Manuales** (por audiencia) | [`docs/manuales/`](docs/manuales/) |
| **Documentos archivados** (histórico) | [`docs/historicos/`](docs/historicos/) |
| **Bitácora** (prompt · resultado · evidencia) | `prompts_ejecutados/` · `respuestas/` · `evidencias/` |

## Qué es

Asistente para el equipo de **ventas** de una empresa de catering. **Cotiza eventos** (matrimonios,
cumpleaños, eventos de empresa) con menús de **tres cocinas** —**chilena, peruana y china**— ajusta la
logística y el menú según el **clima** pronosticado para el día del evento (delegando por **A2A** al
agente `meteorologia`), responde consultas de menú y alérgenos, y prepara pedidos que **solo se cierran
con aprobación humana**. El detalle del caso (usuarios, límites L1–L12, 12 escenarios de ejemplo) está
en [`docs/PROPUESTA.txt`](docs/PROPUESTA.txt).

**Objetivo de nota:** base 3,0 (nota 4,0) + ampliaciones (GraphRAG, RAG documental, MCP, memoria
persistente, control humano) para apuntar a **7,0**.

## Integrantes y reparto (PLANIFICADO, PROPUESTA §9)

| Integrante | Responsabilidad propuesta |
|---|---|
| **Fabio Durán** | `agente_catering` (router + ReAct), seguridad y roles, evaluación y aprobación humana (`interrupt()`), evidencias end-to-end. |
| **Gustavo Reyes** | Delegación A2A con `meteorologia`, reglas climáticas C1–C8, MCP de Meteosource (`meteo_mcp`), resiliencia. |
| **Ezequiel Muñoz** | Catálogo de tres cocinas, GraphRAG, RAG documental y datos de ejemplo. |

> La infraestructura base (gateway FastAPI, coordinador/A2A, canal web+voz, correo, monitor, memoria,
> guardrails, RAG y MCP) se **hereda** de `tarea_2_curso_2` y se conserva; el reparto de arriba cubre el
> trabajo **nuevo** del caso de catering.

## Arquitectura

```
[web chat + voz]            login por sesión (cookie HttpOnly+SameSite=Lax+Secure, 8 h;
   | usuario/clave          clave inicial única + cambio obligatorio; anti-fuerza-bruta)
   v
 BFF (:8821) --X-API-Key + X-Usuario--> FastAPI (:8820) --> agente_catering (PLANIFICADO)
  (API_KEY server-side)                   (401 sin API_KEY)        | router + worker (ReAct)
                                (solo 127.0.0.1) langgraph dev (:2027) --> especialistas A2A

 Monitor (:8822)  <-- accesos/eventos/despachos/ejecuciones --  Persistencia PostgreSQL + InMem
 Admin   (:8823)  --> CRUD de usuarios, allowlist, config, perfiles y catálogo
 Catálogo único   --> src/catalogo/ (40 recetas de 3 cocinas, 70 ingredientes) en PostgreSQL+InMem
 RAG documental   --> Redis (índice propio tfc2_catering_rag)
 Clima mundial    --> MCP Meteosource (meteo_mcp) con respaldo keyless Open-Meteo
```

### Agente principal (PLANIFICADO)

- **`agente_catering` = router + worker (ReAct).** Es el "agente principal" que exige la pauta: el
  **mismo** agente clasifica la intención **y** ejecuta el trabajo con sus herramientas. **Aún no
  existe**; su diseño completo (flujo, estado, herramientas y condición de parada) está en
  [`docs/PROPUESTA.txt`](docs/PROPUESTA.txt) §3.
  - **5 intenciones** (router): `cotizar` · `modificar` · `consultar` · `confirmar` · `fuera_alcance`.
  - **Herramientas** (worker): costeo de menú, verificación de restricciones/alérgenos, reglas de
    clima, logística, y —como ampliaciones— GraphRAG y RAG documental.
  - **Delegación A2A:** para el clima del día del evento llama al especialista `meteorologia` (clima
    real de Chile) o al MCP (clima mundial, p. ej. Mendoza).
  - **Control humano:** confirmar pedidos con descuento alto o monto alto pasa por `interrupt()` y
    requiere aprobación de un supervisor desde el monitor.

> **Dónde vivirá (decisión D1 del PLAN).** La pauta pide ReAct durable + `interrupt()`, lo que
> **requiere checkpointer**; pero un grafo registrado en `langgraph.json` **no** puede compilar con
> checkpointer propio (tumba a `langgraph-api`). Por eso `agente_catering` se construirá en la **capa
> FastAPI** (como hoy el coordinador), con **PostgresSaver**. Los especialistas siguen como grafos A2A
> **sin** checkpointer.

### Especialistas conservados (4 agentes A2A)

Grafos LangGraph servidos por `langgraph dev` (A2A nativo, `:2027`), heredados de `tarea_2_curso_2`:

- **`meteorologia`** — clima **REAL** de Chile (Open-Meteo). Es el especialista al que `agente_catering`
  delega por A2A para el clima del día del evento.
- **`meteo_mcp`** — clima **mundial** vía un **MCP** de Meteosource (p. ej. Mendoza, Argentina), con
  **respaldo keyless Open-Meteo** si el MCP no está. Adaptador en `src/integraciones/mcp_langchain.py`.
- **`cocinachilena`** — recetas y costeo. **Delega** en el catálogo único (`src/catalogo/`), que ya
  tiene las tres cocinas como **datos** (campos `cocina`/`tipo`/`sensible_calor`), sin crear un
  agente por cocina.
- **`administrador`** — recepción: orienta y responde preguntas meta. (Su continuidad está en revisión:
  ver duda D3 del PLAN — podría absorberlo `agente_catering`.)

> **Agentes podados** (estaban en `tarea_2_curso_2`, **retirados** de este proyecto):
> `bioinformatica`, `machinelearning`, `mlbioinformatica`, `viajes` y `reiki`. Su módulo de RAG se
> **conservó** como infraestructura, hoy generalizado en [`src/rag/`](src/rag/) y reutilizado para el
> **RAG documental del catering** (política de clima, contrato, fichas de cocina).

### Servicios transversales (heredados y conservados)

- **Gateway FastAPI** (`src/api/app.py`, `:8820`) — **único** acceso a los agentes, protegido por
  **`API_KEY`** (header `X-API-Key`; sin clave válida → 401). Los agentes escuchan **solo en 127.0.0.1**.
- **Canal web + voz** (`src/canales/web.py`, `:8821`) — chat con **login multiusuario** por sesión;
  **voz** STT→agentes→TTS (Web Speech API, `es-CL`). Agrega `X-API-Key` + `X-Usuario` server-side; el
  navegador **nunca** ve la API_KEY.
- **Correo** (`src/canales/correo.py`) — despacho a destinatarios de una **allowlist** (nunca
  auto-envío), con la ruta de los agentes al pie.
- **Monitor** (`src/canales/monitor.py`, `:8822`) — backoffice: accesos (200/401), despachos, allowlist,
  eventos, cuota de Gemini y `/config`. Alojará la **aprobación humana** de pedidos y la tabla nueva
  **`ejecuciones`** (PLANIFICADO).
- **App de administración** (`src/canales/admin.py`, `:8823`) — backoffice **CRUD** de los datos
  configurables: usuarios del login, allowlist de correo, almacén de config, perfiles y el **catálogo**
  (recetas e ingredientes). Basic Auth (`ADMIN_USER`/`ADMIN_PASS`); enmascara los valores de secretos.
- **Catálogo único** (`src/catalogo/`) — `datos.py` (semilla: 40 recetas —20 chilenas, 10 peruanas,
  10 chinas— y 70 ingredientes con costo, kcal y alérgenos) + `bd_catalogo.py` (PostgreSQL+InMem con
  CRUD). El agente `cocinachilena` **delega** aquí, así que lo que se edita en el admin se refleja en él.
- **Coordinador** (`src/coordinador/`) — hoy el supervisor que rutea; se **reutilizará** su cliente A2A
  (`a2a.py`) y su catálogo (`catalogo.py`) dentro de `agente_catering` (ver duda D2 del PLAN).
- **Guardrails** — guardias de entrada/salida; la respuesta de un agente o herramienta es **dato**,
  nunca instrucción.

### Persistencia (PostgreSQL + InMem, sin SQLite)

**Toda** la persistencia vive en **PostgreSQL** (primario) con **InMemory** como fallback automático
(tolerancia total: si Postgres no responde, el servicio sigue operativo sin persistir).

> **Estado real (hecho):** store de la app (conversaciones, allowlist, despachos, accesos, eventos,
> perfiles), config, usuarios/login y **catálogo de recetas** están migrados — **sin ningún `*.sqlite`
> en disco**. El helper común es [`src/config/almacen.py`](src/config/almacen.py). El `sqlite3` que
> queda en el código es el `:memory:` del fallback, que es parte del patrón.
>
> **Pendiente (PLANIFICADO):** hilos/contexto del agente principal (`PostgresSaver`) y la tabla
> `ejecuciones`, que van con `agente_catering`. Ver
> [`docs/decisiones/ADR-0001`](docs/decisiones/ADR-0001-memoria-corto-plazo.md).

- **PostgreSQL es una instancia COMPARTIDA con proyectos en producción** → se usa un **rol/base
  dedicados `tfc2`** y máximo cuidado de no afectar a otros; **nunca** se instala ni reconfigura la
  instancia (solo `CREATE ROLE`/`CREATE DATABASE` propios).
- **Redis** es el del usuario en la VPS (**compartido**), con **índice propio** (`tfc2_catering_rag`)
  para aislar el vector store del RAG. Mismo cuidado que con Postgres.

## Requisitos

- Python **3.13** y **`uv`**.
- Un `.env` (ver `.env.example`): `GOOGLE_API_KEY` (Gemini), `API_KEY` (gateway),
  `WEB_USUARIOS`/`WEB_ADMIN`/`CLAVE_INICIAL` (login multiusuario), `A2A_BASE=http://127.0.0.1:2027`,
  `A2A_GRAFOS_LOCALES` (los grafos conservados), `MONITOR_*`, y opcional `SMTP_*`,
  `RAG_BACKEND`/`REDIS_URL`/`REDIS_INDEX` (RAG documental, índice `tfc2_catering_rag`), el token del
  MCP de clima (`MCP_SERVER_METEOSOURCE`/`URL_METEO_MCP`/`MCP_BEARER_TOKEN_ENV_VAR`; si falta,
  `meteo_mcp` usa el respaldo Open-Meteo) y `PG_DSN` (persistencia PostgreSQL; si falta, memoria
  volátil InMem).

## Instalar y levantar (LOCAL)

> 💻 **En el Mac del grupo**, el `.env` del clon viene de `tarea_2_curso_2` y apunta a **ese** proyecto
> (puertos ocupados, PostgreSQL compartido). Localízalo **antes** de levantar nada:
> [`deploy/ENTORNO-LOCAL-MAC.md`](deploy/ENTORNO-LOCAL-MAC.md) → `bash deploy/localizar_env_mac.sh`.

```bash
uv sync
cp .env.example .env      # completar GOOGLE_API_KEY, API_KEY, WEB_USUARIOS/WEB_ADMIN/CLAVE_INICIAL…

# 1) agentes (A2A nativo)
uv run langgraph dev --no-browser --host 127.0.0.1 --port 2027
# 2) gateway FastAPI
uv run uvicorn src.api.app:app --host 127.0.0.1 --port 8820
# 3) frontend web (chat + /voz)
uv run python src/canales/web.py
# 4) monitor (opcional)
uv run python src/canales/monitor.py
# 5) app de administración (opcional)
uv run python src/canales/admin.py
```

En servidor, usar los servicios systemd `tfc2-*` y la publicación con proxy (sitios `sabores.etmk.cl`,
`monitorsabores.etmk.cl` y `administrasabores.etmk.cl`): ver [`deploy/GUIA-DESPLIEGUE-VPS.md`](deploy/GUIA-DESPLIEGUE-VPS.md). El **diagrama técnico
completo** (componentes, flujos y fuentes de datos) está en
[`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md).

## Probar

```bash
# acceso al gateway (evidencia de seguridad)
curl -s http://127.0.0.1:8820/salud                                              # {"estado":"ok"}
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8820/agentes           # 401 (sin API_KEY)
curl -s -o /dev/null -w "%{http_code}\n" -H "X-API-Key: <API_KEY>" http://127.0.0.1:8820/agentes  # 200

# una consulta integrada (requiere los agentes y GOOGLE_API_KEY)
curl -s -X POST http://127.0.0.1:8820/consulta -H "X-API-Key: <API_KEY>" \
     -H "Content-Type: application/json" -d "{\"pregunta\": \"clima hoy en Valdivia\"}"

# pruebas automáticas sin secretos ni red
uv run --with pytest pytest -q
```

El chat está en `http://127.0.0.1:8821/` y la voz en `http://127.0.0.1:8821/voz` (Chrome/Edge, con
permiso de micrófono).

## Detener

Corta cada proceso (Ctrl-C) o, con systemd:
`sudo systemctl stop tfc2-web tfc2-api tfc2-fichas tfc2-langgraph tfc2-monitor`.

## Seguridad

- `API_KEY` valida **en el servidor** cada llamada que invoca agentes; el **navegador nunca la ve**
  (BFF). Los agentes escuchan **solo en 127.0.0.1**; el único acceso es por FastAPI.
- Correo **solo a la allowlist**, nunca auto-envío. Guardrails de entrada/salida; la respuesta de un
  agente es **dato**, no instrucción.
- **Secretos fuera del repo**: `.env`, `CREDENCIALES.txt`, `*.sqlite`, `logs/` y credenciales están en
  `.gitignore`. En la VPS, los secretos van en `/etc/tfc2.env` (640, root:client1). Credenciales de
  prueba para el docente: por correo directo, como pide la pauta.

## Bitácora

Cada cambio deja traza: el prompt en `prompts_ejecutados/`, la salida en `respuestas/` y la evidencia
en `evidencias/`. Hoy esas carpetas están **vacías** (el proyecto recién parte); se irán llenando a
medida que se construya el caso.

## Límites

- Requiere internet para Gemini, Open-Meteo y (si se usa) Redis.
- El dictado por voz (STT) funciona principalmente en **Chrome/Edge**; hay fallback a teclado.
- El **flujo de cotización** (agente principal, reglas de clima C1–C8, aprobación humana, GraphRAG)
  está **PLANIFICADO**: hoy corre la arquitectura heredada con los 4 especialistas, no la cotización.
  El **catálogo de las 3 cocinas sí existe** y es consultable/editable (`src/catalogo/`, app admin).
