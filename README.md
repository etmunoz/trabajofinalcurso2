<!--encabezado-grupo-->
> **Archivo:** `README.md`  
> **Objetivo:** Trabajo Final · Curso 2 ("Catering Sabores de Chile") — qué es, arquitectura, cómo correr local y probar  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261110 1514 · **Última modificación:** 20261203
<!--/encabezado-grupo-->

# Trabajo Final · Curso 2 — "Catering Sabores de Chile"

Sistema **multiagente A2A** para **cotizar eventos de catering**. Deriva de `tarea_2_curso_2`
(conserva toda su arquitectura) y la reorienta al caso de catering. **Todo en español (Chile)**,
horarios en `America/Santiago`.

> **Estado del repositorio (2026-12-01).** «Operativo» acá significa **comprobado llamando al
> sistema en producción**, no leyendo el código:
> [`evidencias/entrega/estado_operativo_20261201.txt`](evidencias/entrega/estado_operativo_20261201.txt).
>
> | Hito ([`ROADMAP.md`](ROADMAP.md)) | Estado |
> |---|---|
> | 0–2 · Separación aislada, rewiring, persistencia PostgreSQL+InMem, app admin | ✅ **operativo** |
> | 3 · Agente principal `agente_catering` (router + worker ReAct, parada P1–P4) | ✅ **operativo** |
> | 4 · Delegación A2A del clima + reglas C1–C8 | ✅ **operativo** |
> | 5 · Roles `vendedor`/`supervisor` (L7–L9) + resiliencia (modelo de respaldo, réplica local, C7) | ✅ **operativo** |
> | 6 · Registro `ejecuciones` + `id_ejecucion` en cada respuesta | ✅ **operativo** (desplegado) |
> | 7 · Ampliaciones: memoria, MCP, RAG, control/eval, GraphRAG | ✅ **las cinco operativas y verificadas en vivo** |
> | 8 · Evidencias por criterio | ✅ [`evidencias/entrega/`](evidencias/entrega/), con QA en vivo — **salvo la voz** |
> | — · Correo a la allowlist (E10) | ✅ **operativo**: enviado **y recibido** en la bandeja |
> | — · Dos fuentes de pronóstico (ADR-0003) | ✅ **en servicio** desde el 2026-12-01 15:02 UTC |
> | — · Observabilidad avanzada (6ª ampliación) | ✅ **operativa y declarada** (ADR-0005) |
> | — · Canal de voz | ⚠️ desplegado y servido, sin grabación — **y la pauta no la pide**: sale de nuestro `REQ-ALC-03` ([`docs/EVIDENCIA-DE-VOZ.md`](docs/EVIDENCIA-DE-VOZ.md)) |
>
> **Los seis criterios de la pauta están demostrados**, y se declaran **seis ampliaciones** para un
> tope de +3,0 (la sexta es seguro: un extra fallido no descuenta). Lo único sin demostrar es la
> **voz**, que **la pauta no pide** — sale de nuestra propia propuesta. El detalle capacidad
> por capacidad está en [`evidencias/entrega/EVIDENCIAS.md`](evidencias/entrega/EVIDENCIAS.md)
> §Estado operativo.
>
> Medido hoy en `main`: `env -u PG_DSN uv run pytest -q` → **462 passed, 10 skipped**; eval
> versionado offline → **26/26**. La suite corre en **GitHub Actions** en cada PR y en un hook
> `pre-push`.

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

## Ficha de entrega (pauta, "Ficha mínima para reproducirlo")

### Alcance y flujos

**Quién lo usa:** el equipo de ventas (rol `vendedor`) y supervisores (rol `supervisor`). **Qué resuelve:**
cotiza eventos de 10 a 300 personas en la RM, Valparaíso, O'Higgins y Mendoza con platos de tres cocinas;
ajusta menú y logística según el clima del día; responde consultas de menú, alérgenos y condiciones; y
confirma pedidos con control de permisos. **Límites:** L1–L12 de [`docs/PROPUESTA.txt`](docs/PROPUESTA.txt)
§1.4 (sin pagos, sin otras cocinas, precios y clima solo desde herramientas).

El **mismo agente** (`src/agente_catering/graph.py`) enruta y ejecuta:

| Intención (router) | Trabajo que ejecuta | Ejemplo | Resultado esperado |
|---|---|---|---|
| `cotizar` | extrae datos → valida L1–L3 → **ciclo ReAct** (`costear_menu`, `consultar_clima_evento` **A2A**, `aplicar_reglas_clima`, `calcular_logistica`) → plantilla determinista | "Cotiza un matrimonio para 80 personas el sábado en Pirque, al aire libre, de día. Lomo saltado y arroz chaufa." | `COTIZACIÓN N°` con menú, logística, bloque de clima con su fuente y reglas (p. ej. carpa obligatoria C1), total |
| `modificar` | parte del evento guardado en el hilo (memoria) y recotiza | "En la cotización 3 agrega 20 personas y actualiza el clima." | misma cotización, versión v2 |
| `consultar` | **ciclo ReAct** de consulta (`verificar_restricciones`, `listar_platos`, `buscar_documentos` RAG, `buscar_grafo` GraphRAG) | "¿Qué platos chinos son sin gluten y sin maní?" | lista de platos / fragmento con su fuente / recorrido del grafo |
| `confirmar` | `flujo_pedido`: control **L7/L8/L9 antes de escribir**; aprobación humana con `interrupt()` | "Confirma la cotización 3 con 15 % de descuento." | confirmado, **pendiente de aprobación** o **Acción bloqueada** |
| `fuera_alcance` | respuesta de límite | "Cotiza sushi para 30 personas." | límite + alternativa del catálogo |

**Condición de parada del ReAct (explícita):** P1 el modelo responde sin pedir herramientas · P2 tope de
`MAX_PASOS_REACT` (6) decisiones · P3 una herramienta falla 2 veces · P4 una herramienta responde
`FUERA_DE_LIMITE`. Queda visible en la ruta (`react:pasoN:parada_P1`) y en el registro.

### Entorno

Python 3.13 + `uv` (`uv sync`). Levantar local: ver [Instalar y levantar](#instalar-y-levantar-local).
Pruebas sin red ni secretos: `uv run pytest -q`. Eval versionado: `uv run python -m tools.eval_catering`.

### Acceso al servicio

- **Dónde se hace cada cosa:** el **monitor** solo **observa**; la **administración** es donde se
  **acciona** — incluida la **aprobación de pedidos** (`/aprobaciones`, que un `supervisor` puede
  usar sin tener el resto) y la **rotación de secretos** (`/config`).
- **Observabilidad:** el monitor muestra la **línea de tiempo** de cada ejecución (qué nodo, qué
  herramienta, cuántos ms, dónde se cortó), la **lentitud** con p50/p95, la **salud de los
  servicios externos** con historia, y la **auditoría** de quién cambió qué.
  Ver [ADR-0005](docs/decisiones/ADR-0005-observabilidad.md).
- **Acceso:** los **tres** sitios usan la **misma tabla de usuarios**, y **ver y accionar son
  permisos distintos**: `admin` (los tres, con acciones) · `supervisor` (chat y monitor, aprueba) ·
  **`lector`** (ve el monitor y la administración **sin accionar**: el rol de revisión, para los
  profesores) · `user` (solo el chat, es *vendedor*). Se administran en
  `administrasabores.etmk.cl` → **Usuarios**. Ver [ADR-0004](docs/decisiones/ADR-0004-usuarios-unicos.md).
- **URL:** <https://sabores.etmk.cl> (chat + voz, login por sesión). Monitor (registro `ejecuciones` y
  aprobación de pedidos): <https://monitorsabores.etmk.cl>.
- **Autenticación:** login usuario/clave del sitio (el sitio agrega la `X-API-Key` del gateway del lado del
  servidor; el gateway solo escucha en 127.0.0.1). Sin sesión, `POST /api/consulta` → **401**.
- **Credenciales de prueba:** se entregan **por correo a los profesores**, nunca en el repositorio.
  Van **dos cuentas, con roles distintos**: una `user` (vendedor) y una `supervisor`. No es comodidad:
  **la aprobación humana no se puede demostrar con una sola**. Si la cuenta del revisor es
  `supervisor`, el descuento del 15 % se aprueba solo y verá «confirmado» donde la evidencia promete
  «pendiente_aprobacion»; si es solo vendedor, llega al pendiente y no puede resolverlo. El flujo
  completo necesita las dos: el vendedor pide, el supervisor decide en
  `administrasabores.etmk.cl/aprobaciones`. Se siembran con `USUARIO_PRUEBA_VENDEDOR` y
  `USUARIO_PRUEBA_SUPERVISOR` (ver `.env.example`).
- **Repetir con curl** (con la cookie de sesión):

```bash
curl -s -c c.txt -o /dev/null -d "usuario=<usuario>&clave=<clave>" https://sabores.etmk.cl/login
curl -s -b c.txt -H "Content-Type: application/json" https://sabores.etmk.cl/api/consulta \
     -d '{"pregunta":"¿Qué platos chinos son sin gluten y sin maní?"}'        # → id_ejecucion, ruta
curl -s -b c.txt https://sabores.etmk.cl/api/ejecuciones/<id_ejecucion>         # → la fila del registro
curl -s -o /dev/null -w "%{http_code}\n" -H "Content-Type: application/json" \
     -d '{"pregunta":"hola"}' https://sabores.etmk.cl/api/consulta              # → 401 sin sesión
```

O todo de una vez, **incluido el ciclo completo de la aprobación humana**:

```bash
QA_USUARIO_CLIENTE=… QA_CLAVE_CLIENTE=… \
QA_USUARIO_SUPERVISOR=… QA_CLAVE_SUPERVISOR=… \
  uv run python tools/qa_entrega.py
```

Con las dos cuentas comprueba lo que la pauta pide repetir: el cliente pide un descuento que deja el
pedido pendiente, **no puede aprobárselo a sí mismo** (403 en la administración, y la cotización
sigue pendiente), y un `supervisor` lo decide en `administrasabores.etmk.cl/aprobaciones`. Con solo
las del cliente corre igual y omite ese cierre.

### Configuración (solo nombres; valores en `.env` / `/etc/tfc2.env`)

`GOOGLE_API_KEY` (Gemini) · `MODELO` / `MODELO_RESPALDO` / `MODELO_TIMEOUT` (modelo principal, de
respaldo y timeout) · `MAX_PASOS_REACT` (parada P2) · `DESCUENTO_MAX_VENDEDOR` / `MONTO_APROBACION` (L7/L8)
· `API_KEY` (gateway) · `API_BASE` · `A2A_BASE` /
`A2A_GRAFOS_LOCALES` / `A2A_TIMEOUT_CONN` / `A2A_TIMEOUT_READ` (delegación) · `MCP_SERVER_METEOSOURCE` /
`MCP_BEARER_TOKEN_ENV_VAR` (MCP) · `PG_DSN` (PostgreSQL) · `RAG_BACKEND` / `REDIS_URL` / `REDIS_INDEX` /
`RAG_DOCS` (RAG) · `WEB_USUARIOS` / `WEB_ADMIN` / `CLAVE_INICIAL` (login) · `MONITOR_*` / `ADMIN_*` ·
`SMTP_*` (correo). Plantillas: [`.env.example`](.env.example), [`deploy/tfc2.env.example`](deploy/tfc2.env.example).

### Datos de ejemplo

Catálogo de 40 recetas y 70 ingredientes (`src/catalogo/datos.py`), documentos del RAG
(`data/catering/recetas/` y `data/catering/politicas/`), casos del eval (`evals/casos_catering.jsonl`,
26 casos) y pronósticos fijos (`evals/pronosticos/*.json`). Todos ficticios/autorizados.

### Evidencias y ampliaciones declaradas

Tabla por criterio de la pauta: [`evidencias/entrega/EVIDENCIAS.md`](evidencias/entrega/EVIDENCIAS.md).

| Ampliación declarada | Puntos | Cómo reproducir |
|---|---|---|
| GraphRAG | +1,0 | Pregunta: "Arma un menú con un plato de cada cocina, sin gluten ni maní, apto para un evento al aire libre a 33 °C, sin comprar en el almacén asiático." → `buscar_grafo` devuelve recorridos `Receta –CONTIENE→ Ingrediente –TIENE_ALERGENO→ Alérgeno` / `–LO_PROVEE→ Proveedor` / `–SENSIBLE_A→ calor`. Grafo: tabla `grafo_aristas` (`uv run python -m tools.cargar_catering`). |
| RAG documental | +0,5 | "Si llueve y cancelo a 5 días, ¿me devuelven el anticipo?" → fragmentos de `condiciones_contrato.md` con su fuente. |
| MCP | +0,5 | "Cóctel para 50 personas el <fecha ≤ 7 días> en Mendoza, Argentina, en un viñedo al aire libre." → registro `delegaciones: MCP`. **Hoy lo entrega el servidor MCP propio** (ADR-0002): la clave de Meteosource está rechazada y la traza muestra la degradación ocurriendo. |
| Memoria persistente | +0,5 | Cotizar → reiniciar `tfc2-api` → en la **misma sesión** "En la cotización N agrega 20 personas" (no vuelve a pedir fecha ni lugar; PostgresSaver). |
| Evaluación / control | +0,5 | Aprobación humana: "Confirma la cotización N con 15 % de descuento" → pendiente → el supervisor aprueba/rechaza en `administrasabores.etmk.cl/aprobaciones` y cambia el resultado. Casos versionados: `uv run python -m tools.eval_catering` (26/26). |

## Integrantes y reparto (PROPUESTA §9)

| Integrante | Responsabilidad **propuesta** | Lo que quedó en el repositorio |
|---|---|---|
| **Fabio Durán** | `agente_catering` (router + ReAct), seguridad y roles, evaluación y aprobación humana (`interrupt()`), evidencias end-to-end. | **Eso, y además lo asignado a Gustavo.** Los **11 archivos** de `src/agente_catering/` los introdujo él: router+ReAct, reglas `L1–L12` y `C1–C8`, clima por A2A/MCP (`clima.py`), permisos, aprobación, registro, GraphRAG y el eval. Más CSRF en el monitor y el control anti-IDOR. **13 commits.** |
| **Gustavo Reyes** | Delegación A2A con `meteorologia`, reglas climáticas C1–C8, MCP de Meteosource (`meteo_mcp`), resiliencia. | **Sin commits en el repositorio.** Su parte la cubrieron Fabio (`reglas.py`, `clima.py`) y Ezequiel (servidor MCP propio, respaldo MET Norway). |
| **Ezequiel Muñoz** | Catálogo de tres cocinas, GraphRAG, RAG documental y datos de ejemplo. | Catálogo, `src/rag/`, datos y corpus; **servidor MCP propio** (ADR-0002) y **respaldo MET Norway** (ADR-0003); despliegue, documentación, bitácora y evidencias. El GraphRAG lo integró Fabio dentro del agente. **88 commits.** |

> **Por qué están las dos columnas.** La primera es el reparto **acordado** en la PROPUESTA §9 y se
> deja como se escribió: es el acuerdo del grupo, no un registro de lo hecho. La segunda es lo que
> dice **git**, que es comprobable y no opinable:
>
> ```bash
> git log --format='%an' --all | sort | uniq -c | sort -rn
> git log --diff-filter=A --format='%an' -1 -- src/agente_catering/reglas.py
> ```
>
> Se distinguen a propósito. Confundir «responsabilidad asignada» con «autoría» en un trabajo con
> nota es justamente lo que esta tabla evita.

> La infraestructura base (gateway FastAPI, coordinador/A2A, canal web+voz, correo, monitor, memoria,
> guardrails, RAG y MCP) se **hereda** de `tarea_2_curso_2` y se conserva; el reparto de arriba cubre el
> trabajo **nuevo** del caso de catering.

## Arquitectura

```
[web chat + voz]            login por sesión (cookie HttpOnly+SameSite=Lax+Secure, 8 h;
   | usuario/clave          clave inicial única + cambio obligatorio; anti-fuerza-bruta)
   v
 BFF (:8821) --X-API-Key + X-Usuario--> FastAPI (:8820) --> agente_catering
  (API_KEY server-side)                   (401 sin API_KEY)        | router + worker (ReAct)
                                (solo 127.0.0.1) langgraph dev (:2027) --> especialistas A2A

 Monitor (:8822)  <-- accesos/eventos/despachos/ejecuciones --  Persistencia PostgreSQL + InMem
 Admin   (:8823)  --> CRUD de usuarios, allowlist, config, perfiles y catálogo
 Catálogo único   --> src/catalogo/ (40 recetas de 3 cocinas, 70 ingredientes) en PostgreSQL+InMem
 RAG documental   --> Redis (índice propio tfc2_catering_rag)
 Clima mundial    --> MCP: Meteosource (meteo_mcp) -> MCP PROPIO :8824 -> Open-Meteo directo
```

### Agente principal `agente_catering` (router + worker)

- **El mismo agente clasifica la intención y ejecuta el trabajo** (`src/agente_catering/graph.py`). Router
  con salida estructurada del LLM y **respaldo por palabras clave** si el LLM falla o no hay cuota.
- **Herramientas** (`herramientas.py`): costeo, restricciones, clima (A2A/MCP), reglas C1–C8, logística,
  RAG y GraphRAG. Las reglas y límites son **funciones puras** (`reglas.py`); los montos y el clima salen
  solo de herramientas (L5/L6) y la cotización se arma con una **plantilla determinista**.
- **Delegación A2A** (`clima.py`): encargo JSON a `agente_meteorologia`; si falla, **1 reintento** por la
  réplica local; si también falla, regla C7 y mensaje claro. Mendoza → **MCP**, con la cadena del
  ADR-0002: Meteosource → **servidor MCP propio** → Open-Meteo directo. Hoy responde el propio.
- **Seguridad**: `confirmar_pedido`/`enviar_cotizacion` no están en el ReAct; `flujo_pedido` aplica
  L7/L8/L9 **antes** de escribir. El rol se lee del store de usuarios (no lo decide el cliente).
- **Resiliencia**: modelo principal → `MODELO_RESPALDO` → ruta determinista; sin bucles (P2/P3).
- **Registro**: cada turno escribe una fila en `ejecuciones` y la respuesta lleva su `id_ejecucion`.
- **Vive en la capa FastAPI (D1)** con PostgresSaver (`src/memoria/checkpointer.py`); los especialistas
  siguen como grafos A2A sin checkpointer.

### Especialistas conservados (4 agentes A2A)

Grafos LangGraph servidos por `langgraph dev` (A2A nativo, `:2027`), heredados de `tarea_2_curso_2`:

- **`meteorologia`** — clima **REAL** de Chile. Es el especialista al que `agente_catering` delega por
  A2A para el clima del día del evento. Pide el pronóstico por `fuentes.pronostico()`, el **punto
  único** con **dos fuentes**: Open-Meteo y, si se cae, **MET Norway** (ADR-0003).
- **`meteo_mcp`** — clima **mundial** por **MCP** (p. ej. Mendoza, Argentina). Cadena del ADR-0002:
  Meteosource → **servidor MCP propio** (`src/integraciones/mcp_servidor_meteo.py`, `:8824`, sin clave
  de terceros) → Open-Meteo directo. **Hoy responde el servidor propio**, porque la clave de
  Meteosource está rechazada. Adaptador en `src/integraciones/mcp_langchain.py`.
- **`cocinachilena`** — recetas y costeo. **Delega** en el catálogo único (`src/catalogo/`), que ya
  tiene las tres cocinas como **datos** (campos `cocina`/`tipo`/`sensible_calor`), sin crear un
  agente por cocina.
- **`administrador`** — recepción: orienta y responde preguntas meta (se conserva como especialista; D3).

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
  eventos, cuota de Gemini y `/config`; además la **aprobación humana** de pedidos (Aprobar/Rechazar) y el
  registro **`ejecuciones`** del agente principal.
- **App de administración** (`src/canales/admin.py`, `:8823`) — backoffice **CRUD** de los datos
  configurables: usuarios del login, allowlist de correo, almacén de config, perfiles y el **catálogo**
  (recetas e ingredientes). Basic Auth (`ADMIN_USER`/`ADMIN_PASS`); enmascara los valores de secretos.
- **Catálogo único** (`src/catalogo/`) — `datos.py` (semilla: 40 recetas —20 chilenas, 10 peruanas,
  10 chinas— y 70 ingredientes con costo, kcal y alérgenos) + `bd_catalogo.py` (PostgreSQL+InMem con
  CRUD). El agente `cocinachilena` **delega** aquí, así que lo que se edita en el admin se refleja en él.
- **Coordinador** (`src/coordinador/`) — el supervisor heredado ya **no** es la entrada del gateway (D2);
  `agente_catering` reutiliza su cliente A2A (`a2a.py`), su catálogo (`catalogo.py`) y sus guardrails.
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
> **Agente principal:** hilos con `PostgresSaver` y tablas `cotizaciones`, `ejecuciones` y
> `grafo_aristas` (vía `almacen.conn`). Ver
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
  MCP de clima (`MCP_SERVER_METEOSOURCE`/`URL_METEO_MCP`/`MCP_BEARER_TOKEN_ENV_VAR` para el externo,
  `MCP_SERVER_METEO` para el **servidor propio**; si faltan los dos, `meteo_mcp` usa Open-Meteo
  directo), `METNO_USER_AGENT` (el respaldo MET Norway **exige** un User-Agent con contacto) y `PG_DSN` (persistencia PostgreSQL; si falta, memoria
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

# una cotización (requiere los agentes y GOOGLE_API_KEY) → id_ejecucion → registro
curl -s -X POST http://127.0.0.1:8820/consulta -H "X-API-Key: <API_KEY>" -H "X-Usuario: <usuario>" \
     -H "Content-Type: application/json" \
     -d '{"pregunta": "Cotiza un cumpleaños de 40 personas el <dd/mm/aaaa> en Colina, en el jardín, de día"}'
curl -s -H "X-API-Key: <API_KEY>" http://127.0.0.1:8820/ejecuciones/<id_ejecucion>

# pruebas automáticas sin secretos ni red + eval versionado
uv run pytest -q
uv run python -m tools.eval_catering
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
en `evidencias/` (registros `NNNN-tema`). Las evidencias **por criterio de la pauta** están en
[`evidencias/entrega/`](evidencias/entrega/).

Cada registro tiene su prompt y su respuesta, y **todos tienen carpeta de evidencia menos uno**: la
del registro **0021** (`monitor-csrf`) **no existe porque su evidencia son pruebas**, en
[`tests/test_monitor_csrf.py`](tests/test_monitor_csrf.py). Una prueba que corre en cada PR vale más
que una salida pegada en un archivo, que envejece sin avisar — de hecho ese archivo ya creció desde
entonces, y no hubo que actualizar nada. Se dice acá para que el salto `0020 → 0022` no se lea como
un registro perdido.

## Límites

- Requiere internet para Gemini, Open-Meteo (o MET Norway, su respaldo) y (si se usa) Redis.
- El dictado por voz (STT) funciona principalmente en **Chrome/Edge**; hay fallback a teclado.
- El pronóstico cubre 7 días (más allá: C7, recotizar). Los precios son referenciales (costo de insumos
  del catálogo + logística).
- El clima real no siempre gatilla la regla que se quiere mostrar: las reglas se prueban también con
  pronósticos fijos (`evals/pronosticos/`).
