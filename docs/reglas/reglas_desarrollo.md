<!--encabezado-grupo-->
> **Archivo:** `docs/reglas/reglas_desarrollo.md`  
> **Objetivo:** Fuente única de verdad del contexto, arquitectura y estándares del repositorio  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261128 1726 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# 📐 Reglas de Desarrollo — Trabajo Final Curso 2 ("Catering Sabores de Chile")

Fuente única de verdad para el **contexto, arquitectura y estándares** (código, proceso, documentación)
de este repositorio. Aplica por igual a personas y a cualquier LLM que modifique el repo. Las prácticas
**generales** viven en el manual central ([`etmunoz/ingenieria`](https://github.com/etmunoz/ingenieria))
y aquí **se referencian, no se copian**.

---

## 0. Jerarquía documental — qué manda sobre qué

| Orden | Documento | Gobierna |
|---|---|---|
| 1 | **Pauta oficial** `docs/Pauta_tarea_final_Curso_2.pdf` | Lo que la tarea exige (criterios de nota). Obligación externa. |
| 2 | [`docs/requerimientos/constitucion.md`](../requerimientos/constitucion.md) | Principios del producto (P1–P4). La cambia solo el PM. ✅ Escrita (2026-11-28). |
| 3 | `docs/requerimientos/especificacion.md` | **Qué** debe hacer el sistema, con identificadores. **🚧 Pendiente.** Hoy el "qué" vive en [`docs/PROPUESTA.txt`](../PROPUESTA.txt) (diseño del grupo) y [`PLAN.md`](../../PLAN.md). |
| 4 | Manual de ingeniería (central) | **Cómo** se construye software. Doctrina general. |
| 5 | **Este documento** | Cómo se aplican los anteriores a este repo. |
| 6 | [`ROADMAP.md`](../../ROADMAP.md) + bitácora (`respuestas/`) | Dónde estamos. Vivo, no normativo. |

**Conflictos:** externo (fila 1) manda; "qué hace" → especificación/PROPUESTA; si choca con la
constitución, no se hace; choque de ingeniería → manual central; si no se resuelve, **se para y se
consulta al PM**.

---

## 1. Contexto del Proyecto

- **Nombre**: Trabajo Final Curso 2 — "Catering Sabores de Chile" (repo `etmunoz/trabajofinalcurso2`).
- **Propósito**: sistema multiagente A2A que **cotiza eventos de catering** (menús de 3 cocinas: chilena,
  peruana, china), con costeo, alérgenos, nutrición y **ajustes por clima** (reglas C1–C8, operativas);
  por chat, voz y correo. **Deriva de `tarea_2_curso_2`.**
- **Operación**: servidor propio (VPS, ISPConfig), servicios `systemd`; multiusuario.
- **Idioma del código**: **español** (variables, comentarios, docstrings). Nombres de infraestructura
  (puertos, servicios, env) en minúscula/convención técnica.
- **Entorno**: Python **3.13** gestionado con **`uv`**.
- **Interfaz**: web (chat + voz), monitor y app de administración; gateway HTTP (FastAPI).

### 1.1. Lo que este proyecto no es
Va en la especificación §10 (🚧 pendiente). Por ahora, decisiones de alcance en [`PLAN.md`](../../PLAN.md)
§8 y las **dudas D1–D8**. **Aplica (material de curso):** ante "más eficiente" vs "más legible para quien
nunca lo vio", **gana lo legible** y el motivo se escribe; **nada es caja negra** (cada agente registra
ruta y decisiones, visibles en el monitor); **los errores se muestran** con su causa; **transportabilidad**:
otra persona clona, sigue el README y levanta el sistema sin acceso a la máquina original.

---

## 2. Stack Técnico

| Componente | Tecnología |
|---|---|
| Entorno y dependencias | **uv** (manifiesto único `pyproject.toml`; `uv.lock`) |
| Agentes A2A | **LangGraph** / LangChain 1.x, servidos por `langgraph dev` (A2A nativo) |
| Modelo | **Gemini** (`langchain-google-genai`); embeddings `models/gemini-embedding-001` |
| Gateway | **FastAPI** + uvicorn (valida payloads con Pydantic; rechaza con 422) |
| Web / monitor / admin | **stdlib `http.server`** (BFF propio, sin framework) |
| Persistencia | **PostgreSQL** (`psycopg`) primario + **InMem** fallback; RAG en **Redis** (`langchain-redis`) |
| MCP | `mcp` + adaptador propio `src/integraciones/mcp_langchain.py` |

### 2.1. Reglas de dependencias
- **Un solo manifiesto**: `pyproject.toml` (gestionado por `uv`). `requirements.txt` es un derivado para
  pip y **no debe divergir**. No conviven dos fuentes de verdad.
- **Un solo gestor**: todo comando corre con **`uv run …`**. Prohibido validar con el intérprete del
  sistema. Si un comando falla, repetir la validación dentro del entorno antes de culpar al código.
- **Dependencias pesadas con justificación**, declaradas en `pyproject.toml` y explicadas en el plan.
- **Nadie asume la raíz**: las rutas se construyen desde el módulo (`sys.path.insert` del root en los
  `src/canales/*.py`; `os.path`/`Path` relativos al archivo), nunca absolutas.

### 2.2. Verificación estática
- **Pruebas**: `uv run pytest -q` (suite offline). **Bloqueante antes de mergear** (ver §6, §8).
- **Linter / type-check**: `<ASÍ: por definir — hoy NO hay linter/formateador automático; el estilo se
  valida por revisión manual. Decisión a revisar en una higiene posterior.>` 🚧

---

## 3. Arquitectura de Módulos

> Esta tabla se corrige en el mismo commit que crea o mueve un módulo.

| Paquete | Función |
|---|---|
| `src/coordinador/` | Supervisor `StateGraph` + cliente A2A (`a2a.py`) + catálogo de agentes (`catalogo.py`). |
| `src/agente_meteorologia/` | Clima real (Open-Meteo) + verificación del pronóstico; geocodificador mundial. `fuentes.py` es el **punto único** del pronóstico y `metno.py` el respaldo sin clave (ADR-0003). |
| `src/agente_meteo_mcp/` | Clima mundial por MCP. Cadena del ADR-0002: Meteosource → **servidor propio** (`integraciones/mcp_servidor_meteo.py`, `:8824`) → Open-Meteo directo. Hoy responde el propio. |
| `src/agente_cocinachilena/` | Agente de cocina chilena; `bd_recetas.py` **delega** en el catálogo único. |
| `src/agente_administrador/` | Recepción/orientación (lee las fichas). |
| `src/agente_catering/` | **Agente principal** router+worker (ReAct) de la pauta: **operativo y desplegado**. |
| `src/catalogo/` | `datos.py` (semilla del catálogo 3 cocinas) + `bd_catalogo.py` (catálogo en PostgreSQL+InMem, CRUD). |
| `src/memoria/` | `bd.py` — store de la app (conversaciones, allowlist, despachos, accesos, eventos, perfiles) en PostgreSQL+InMem. |
| `src/config/` | `almacen.py` (helper PostgreSQL+InMem), `ajustes.py`, `estado.py`, `usuarios.py`, `bootstrap.py`. |
| `src/api/` | Gateway FastAPI (`app.py`) + auth (`seguridad.py`, `claves.py`). **Único acceso** a los agentes. |
| `src/canales/` | `web.py` (BFF chat+voz), `monitor.py`, `admin.py` (CRUD), `sesion.py` (**login por sesión compartido con roles ver/accionar**, ADR-0004), `vistas_traza.py` (**visor de observabilidad**, ADR-0005), `correo.py`, `grafo_imagen.py`. |
| `src/observabilidad/` | `traza.py`: traza paso a paso, salud de servicios externos y auditoría de cambios (ADR-0005). **Nada de este módulo lanza**: la traza observa, no decide. |
| `src/integraciones/` | `mcp_langchain.py` (cliente MCP → StructuredTool) y `mcp_servidor_meteo.py` (**servidor** MCP propio sobre Open-Meteo, ADR-0002). |
| `src/rag/` | RAG documental reusable (vector store en Redis). Sin agente que lo use **aún** 🚧. |
| `src/fichas.py` | Agent cards (nombre + descripción) de los agentes. |
| `data/catering/recetas/` | Documentos `.md` del catálogo (corpus del RAG). Salidas regenerables (de `datos.py`). |
| `deploy/` | `systemd/tfc2-*.service`, `tfc2.env.example`, `GUIA-DESPLIEGUE-VPS.md`, `ENTORNO-LOCAL-MAC.md` (localizar el `.env` del Mac), scripts. |
| `tests/` | Suite offline (`conftest.py` fuerza `PG_DSN=""`). |

**Podados** (de `tarea_2_curso_2`): `bioinformatica`, `machinelearning`, `mlbioinformatica`, `viajes`,
`reiki` ❌ — retirados a propósito; solo se conservó el módulo RAG (hoy `src/rag/`).

### 3.1. Decisiones de arquitectura ya tomadas
- **(2026-11-28) Persistencia en PostgreSQL primario + InMem fallback, sin SQLite.** Motivo: tolerancia
  total + "sin SQLite" pedido; InMem salva cuando Postgres no está. PostgreSQL es **compartido** → rol/base
  dedicados `tfc2`.
- **(2026-11-28) Catálogo único** (`bd_catalogo`) del que el agente de cocina **delega**; editable desde
  la app admin. Motivo: una sola fuente; lo que se edita en admin se refleja en el agente.
- **(2026-11-28) `agente_catering` vivirá en la capa FastAPI con `PostgresSaver`** (no como grafo de
  `langgraph.json`). Motivo (duda D1 / ADR-0001): un grafo de `langgraph.json` **no** compila con
  checkpointer propio (tumba `langgraph-api`), y la pauta pide ReAct durable + `interrupt()`.
- **(2026-11-28) Aislamiento**: puertos `2027/8820/8821/8822/8823`, servicios `tfc2-*`, `/etc/tfc2.env`,
  URLs `sabores`/`monitorsabores`/`administrasabores`, índice Redis `tfc2_catering_rag`. Motivo: no chocar
  con `t2c2-*` ni `recetario-*`.

---

## 4. Convenciones de Código

### 4.1. Encabezado de archivos
**Convención del proyecto (se conserva; difiere de los 7 campos de la plantilla central — motivo: es la
convención del grupo del curso, ya usada en todo el repo).** Todo archivo de código empieza con:
```
# --8<-- encabezado-grupo
# Archivo: ruta/del/archivo.ext
# Objetivo: Breve descripción de la responsabilidad.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: AAAAMMDD [HHMM]
# Última modificación: AAAAMMDD
# --8<-- fin-encabezado-grupo
```
**Alcance — qué lo lleva y qué no.** La regla era ambigua fuera de los `.py` y por eso no se podía
verificar. Queda así:

| Lleva los 6 campos | No lo lleva, y por qué |
|---|---|
| Todo lo que **escribe el grupo**: `.py`, `.sh`, `.ps1`, `.toml`, y los `.md`/`.txt` de documentación, manuales y **bitácora** (`prompts_ejecutados/`, `respuestas/`, `EVIDENCIAS.md`) | **Formatos sin comentarios**: `.json`, `.jsonl`, `uv.lock`, `.python-version`, binarios (PDF, PNG) |
| | **Salidas crudas de comando** guardadas como evidencia (`evidencias/**/*.txt` que no sean `EVIDENCIAS.md`): son transcripciones de lo que imprimió una herramienta; anteponerles un encabezado las falsearía como archivo escrito |
| | **Contenido generado**: `data/catering/recetas/*.md` (corpus del RAG, se regenera de `src/catalogo/datos.py`) y `docs/referencias/*` (los genera `scripts/referencias_cruzadas.py`) |
| | **Origen externo que se conserva tal cual**: `docs/PROPUESTA.txt` (diseño acordado con el grupo) y la pauta del curso |
| | **Punteros de una línea**: `CLAUDE.md` |
| | **Lo que se inyecta en otra superficie**: `.github/pull_request_template.md` lo lleva como **comentario HTML invisible**, porque su contenido pasa a ser el cuerpo de cada PR |
| | Lo **gitignored** (`.env`, `CREDENCIALES.txt`): nunca se versiona |

**Mecanismo** (antes era manual, de ahí que se colara):

```bash
uv run python tools/aplicar_encabezados.py --check            # todo el repo, valida los 6 campos
uv run python tools/aplicar_encabezados.py --check --staged   # solo lo que vas a commitear
```

El `pre-commit` corre la variante `--staged` y frena el commit si a un archivo nuevo o modificado le
falta un campo **o si su `Última modificación` no dice hoy** (✅ cerrado el 2026-12-02; antes era un
hueco declarado: la fecha se escribía a mano y se quedaba vieja sola).

El chequeo de la fecha va **solo** en `--staged`, no en el barrido completo: si un archivo está en
el commit, se está modificando hoy, y ahí la regla es exacta. En el barrido completo sería absurda
—la bitácora cerrada no se toca— y bloquearía todo.

> **Por qué se agregó:** nueve archivos editados el 2026-12-02 declaraban el 28-nov o el 01-dic, y
> lo notó el PM leyendo un documento, no el chequeo. Un encabezado que miente sobre su propia fecha
> es peor que no tenerlo, porque invita a confiar en él.

**Deuda declarada: ✅ CERRADA el 2026-12-02.** El barrido completo reportaba **73 archivos**
(2026-11-30) y después **63**; se completaron todos con el modo `--completar`, que solo inserta los
campos que faltan y saca las fechas de git (PR #11). Para recontar en cualquier momento:
`uv run python tools/aplicar_encabezados.py --check`. Son la bitácora de los registros ya cerrados y los documentos de `docs/` y `deploy/` escritos antes de
que el encabezado tuviera 6 campos. **No se reescriben en masa a propósito**: tocar la bitácora de trabajo ya
cerrado le pondría una fecha de modificación que no ocurrió, y el valor de esos registros es ser fieles
a cuando se escribieron. Se corrigen **cuando se vuelva a tocar cada archivo**, que es lo que el
`pre-commit` garantiza de aquí en adelante.

### 4.2. Documentación en el código
Toda función no trivial lleva docstring con **Objetivo / Entrada / Salida** y qué errores lanza. No se
borran docstrings correctos. Se explica lo no obvio, no lo evidente.

### 4.3. Naming
Prioridad: (1) nombre que pide el PM; (2) entidad del dominio; (3) patrón; (4) operación. Evitar sufijos
vacíos (`Service`/`Manager`), mezclar idiomas sin razón.

### 4.4. Tamaño de archivo
Una responsabilidad por archivo; evaluar partición cerca de **500 líneas**, deuda activa sobre **1.000**.

---

## 5. Configuración, Datos y Secretos
- **Config central**: nombres/URLs/constantes operativas se leen del **entorno** (`/etc/tfc2.env` en la
  VPS, `.env` en local) o del **almacén de config** (`src/config/ajustes.py`). El **`.env`/EnvironmentFile
  tiene prioridad** sobre el almacén (`bootstrap.py` no lo pisa).
- **Secretos en variables de entorno**, nunca en el código ni en el historial. `.env`, `CREDENCIALES.txt`
  y `*.sqlite` están en `.gitignore` y **nunca** se commitean con valores reales. Sin `GOOGLE_API_KEY` los
  agentes no responden.
- **`.env.example` obligatorio y al día**: toda variable nueva se agrega **en el mismo commit**. (Ídem
  `deploy/tfc2.env.example` para la VPS.)
- **Qué se versiona**: `data/catering/recetas/*.md` (corpus del RAG, regenerable de `datos.py`) sí; los
  `*.sqlite` no (se reconstruyen). La bitácora (`prompts_ejecutados/`, `respuestas/`, `evidencias/`) sí.

---

## 6. Pruebas y Calidad
- **Framework y comando**: `pytest`; suite completa `uv run pytest -q`.
- **Ubicación**: `tests/`, archivos `test_*.py`; fixtures/globales en `tests/conftest.py` (que **fuerza
  `PG_DSN=""`** → la suite nunca toca un PostgreSQL real).
- **La suite corre offline** (sin red, sin Postgres, sin servicios). Lo que necesita `GOOGLE_API_KEY`/red
  se **skippea**.
- **DoD de cobertura**: cada bug deja un **test de regresión**; cada capacidad pública, al menos un test
  de éxito (y de error si aplica). Un refactor "sin cambio" se confirma corriendo la **suite completa**.
- **Estado actual**: `env -u PG_DSN uv run pytest -q` → **310 passed, 10 skipped** (2026-12-01; antes 285 el 2026-11-30 y 191 el 2026-11-28). Incluye el eval versionado `evals/casos_catering.jsonl` (26/26). La suite corre también en **GitHub Actions** en cada PR y en el hook `pre-push`.
- **Verde es afirmación sobre lo que el chequeo mira, no sobre el sistema.**

---

## 7. Reporte de Estado
- **Ninguna afirmación desnuda**: todo estado con la cifra medida y el comando (`pytest -q → 161 passed,
  10 skipped`), no "eso ya funciona".
- **Tres niveles**: *compila* (1/3) · *integra* (2/3) · *funciona* (observado corriendo, 3/3). Lo escrito
  que valida limpio está en 1/3.
- **Informar qué se probó y qué no**, con cifras y riesgos. En la bitácora, cada registro lleva su
  evidencia.

---

## 8. Control de Versiones y Commits
- **Flujo**: **trunk-based sobre `main`**, en modo **equipo**: los compañeros abren **PRs**; **Ezequiel
  Muñoz mergea a `main` y despliega a la VPS**. Nadie commitea a `main` directo.
- **Mensajes**: Conventional Commits en **español**, minúsculas, sin punto final:
  `tipo(alcance): descripción` (p. ej. `fix(catálogo): …`). Trailer `Co-Authored-By:` cuando aplique.
- **UTF-8 sin BOM** en todo archivo de texto.
- Las reglas de git generales (un commit = un propósito; staging explícito; preservar historia al mover;
  no saltarse hooks) están en el **manual central (cap. 02)** y no se copian aquí.
- **Ningún commit/push por iniciativa propia de un agente**: requieren pedido explícito del PM en el
  momento.

### 8.1. Recepción y revisión de un PR (lo hace Ezequiel antes de mergear)

Ningún PR entra a `main` sin pasar por esto. El orden es fijo: **primero se entiende y se verifica, después
se decide, y recién entonces se mergea y despliega.** Cada PR que se mergea deja **bitácora** (abajo).

**Paso 1 — Revisar qué viene (entender el alcance).**
- Leer el **diff completo**, no solo el título. ¿Qué archivos toca y por qué?
- Marcar si toca **zonas sensibles**: PostgreSQL/Redis compartidos, secretos/`.env`, gateway/`API_KEY`,
  puertos o servicios `tfc2-*`, `deploy/`, o los guardrails del coordinador. Si toca una de estas, la
  revisión es **más estricta** y no se mergea con dudas.

**Paso 2 — ¿Rompe algo? (verificar, no suponer).**
- El **CI** (`.github/workflows/ci.yml`) ya corrió en el PR: «Pruebas (offline)» y «Escaneo de secretos» deben estar en
  **✅**. Es requisito, pero **no reemplaza** mirar el diff. **Nota:** GitHub cobra la *branch protection*
  en repos privados, así que el ✅/❌ es **informativo** (no bloquea el botón de merge); hacerlo cumplir es
  responsabilidad del PM al mergear (por eso es el único que mergea).
- Ante la duda, traer la rama y correr la suite **offline**: `git fetch` + checkout de la rama del PR +
  `uv run pytest -q` → **verde**, y sigue corriendo **sin red ni Postgres**.
- Pasar el **DoD** (§13) punto por punto: sin secretos, sin SQLite, aislamiento respetado, todo en
  **español**, `.env.example`/`tfc2.env.example` al día, documentación afectada actualizada. Quien abre
  el PR ya lo tuvo delante: [`.github/pull_request_template.md`](../../.github/pull_request_template.md)
  lo trae como checkboxes. Que lo haya marcado **no** reemplaza verificarlo.

**Paso 3 — Cómo abordarlo (clasificar y actuar).**
- **Verde** (cumple DoD + CI/suite verde + no rompe + sin dudas en zona sensible): **mergear a `main`** y
  **desplegar** a la VPS; verificar en vivo que el sitio/servicio afectado sigue respondiendo.
- **Ajustes menores** (falta un test, un dato en `.env.example`, texto en inglés, doc sin actualizar): se
  **piden cambios en el PR** citando el punto del DoD; **no se mergea** hasta que estén.
- **Rompe o hay riesgo** (CI/suite en rojo, conflicto con `main`, secreto en el diff, `DROP`/global sobre
  el recurso compartido, o salta el aislamiento): **no se mergea**. Se devuelve con **el problema concreto
  y cómo corregirlo**. Un secreto en el diff además obliga a **rotar la clave**, aunque se quite después.
- Reglas duras: **nunca** mergear con el CI/suite en rojo, con un secreto, ni saltándose el aislamiento.

**Paso 4 — Documentar el PR: prompt, respuesta y evidencia (SIEMPRE, obligatorio).**
**Todo PR que se recibe deja bitácora**, numerada y consecutiva — sin excepción, y cualquiera sea el
desenlace (merge, ajustes pedidos o rechazo). No es "cuando amerite": en un PR es **siempre** parte de la
regla. Son tres artefactos, no uno:
- `prompts_ejecutados/NNNN-pr-<nº>-<tema>.md` — **el PR como prompt**: número, rama, autor, qué trae
  (commits/archivos) y qué se pidió (revisar / mergear / desplegar).
- `respuestas/NNNN-pr-<nº>-<tema>.md` — **la respuesta bien documentada**: la revisión §8.1 paso a paso,
  la **decisión y su porqué** (merge / ajustes / rechazo), y qué se desplegó.
- `evidencias/NNNN-pr-<nº>/EVIDENCIAS.md` — **la evidencia generada**: resultado del CI, salida de
  `uv run pytest -q`, paridad de dependencias si cambió, resumen del diff y la verificación en vivo
  post-deploy.

El registro se escribe en el **mismo flujo** del merge (no "después, si queda tiempo"). Un PR sin su
bitácora **no está terminado**.

---

## 9. Seguridad
- **Modelo de amenaza (1 línea)**: se protege el servicio de agentes (que gasta cuota de Gemini y manda
  correo) de accesos no autorizados; se asume confiable la red local `127.0.0.1` detrás del proxy HTTPS.
- **Único acceso**: el **gateway FastAPI** con `API_KEY` (header `X-API-Key`; 401 sin clave). Los agentes
  (`:2027`) y el gateway (`:8820`) escuchan **solo 127.0.0.1**; se publican solo web/monitor/admin por
  proxy HTTPS (Force-HTTPS + HSTS).
- **Ningún dato sensible en logs** (ni claves ni cuerpos con datos). Correo **solo a la allowlist**.
- **Guardrails** de entrada/salida en el coordinador: lo que devuelve un agente es **dato**, nunca
  instrucción.
- **Antes de desplegar**: `API_KEY`/`GOOGLE_API_KEY` presentes; tráfico solo cifrado (Force-HTTPS);
  secretos en `/etc/tfc2.env` (640 root:client1), nunca en el repo.

> **Aplica (múltiples usuarios/roles):** login por sesión (PBKDF2+salt, clave inicial única + cambio
> obligatorio, cookie HttpOnly+SameSite+Secure, anti-fuerza-bruta). **Implementado (2026-11-30, rama
> `feat/agente-catering`)**: roles `vendedor`/`supervisor` (leídos del store, `usuarios.rol_de`), bloqueos
> L7–L9 en `flujo_pedido` antes de escribir, **aprobación humana** (`interrupt`, `POST /aprobar` solo
> supervisor) y control de pertenencia anti-IDOR. El gate de autorización se verifica **contra el sistema
> corriendo** (`tools/qa_entrega.py`), no solo leyendo el código.

> **Aplica (datos personales):** se guardan correos de la allowlist y usuarios de login. Bajas de
> destinatarios son **lógicas** (`activo=0`), auditables. No se exponen valores de secretos en el admin
> (se enmascaran).

---

## 10. Planes, Revisiones y Documentación
- **Planes**: hoy el plan maestro es [`PLAN.md`](../../PLAN.md) + [`ROADMAP.md`](../../ROADMAP.md). Planes
  puntuales: formato liviano (alcance, archivos, cómo se valida), rigor proporcional al riesgo.
- **Revisiones / bitácora**: cada avance deja **registro** en `prompts_ejecutados/` (prompt) +
  `respuestas/` (resultado) + `evidencias/` (evidencia), numerados y consecutivos. Es la convención del
  grupo (se conserva).
- **La documentación es parte del cambio**: todo cambio que agregue/quite/mueva un agente, herramienta
  con efecto externo, servicio, fuente de datos, puerto o flujo **actualiza en el mismo commit**:
  [`docs/ARQUITECTURA.md`](../ARQUITECTURA.md), [`AGENTS.md`](../../AGENTS.md), **este documento si cambió
  una regla**, y el `deploy/` si cambió el despliegue.

---

## 11. Capitalizar el Error que Cuesta Tiempo
Las dos reglas generales (las **tres preguntas** del cap. 23 §7 y el **barrido** del cap. 13 §6.1) son del
manual central y **no se copian**. Lo propio del proyecto es la bitácora de abajo.

### 11.1. Trampas que ya costaron tiempo
- **Nombre de receta case-sensitive** (2026-11-28). Síntoma: el agente respondía "No tengo la receta de
  pastel de choclo" con el usuario escribiendo minúsculas. Causa: `bd_catalogo` hacía match exacto.
  Mecanismo: `bd_catalogo._resolver` resuelve exacto (sin distinguir mayúsculas) y, si no, parcial;
  `ver/costear/alergenos` lo usan. (Cubierto por `tests/test_bd_recetas.py`.)
- **`langgraph.json` + checkpointer propio** tumba `langgraph-api`. Mecanismo: los grafos compilan **sin**
  checkpointer; el estado durable (PostgresSaver) va solo en la capa FastAPI (ADR-0001).
- **`.env`/`CREDENCIALES.txt` colados al deploy** (2026-11-28). Síntoma: el primer `rsync` subió
  `CREDENCIALES.txt` a la VPS. Mecanismo: `deploy/deploy_local_a_vps.sh` excluye `CREDENCIALES.txt` y
  `CLAVE-COORDINADOR.txt` (además de `.env`, `*.sqlite`, bitácora).
- **ISPConfig: el glob `tfc2-*.service` no lo expande `administrator`** (no traversa el home de web6).
  Mecanismo: el glob lo hace root (`sudo bash -c 'cp …'`); para un archivo único basta `sudo cp /ruta/…`.
- **ISPConfig: si solo se crea el Website y no se guarda la pestaña Redirección**, sirve la página
  "Welcome!" por defecto (pasó con el monitor). Mecanismo: verificar el proxy por SSH tras publicar.
- **PostgreSQL/Redis compartidos de producción**: nunca `DROP`/limpieza global; rol/base `tfc2` e índice
  Redis propios; cuidado con no afectar a otros proyectos.

---

## 12. Comandos Frecuentes
```bash
uv sync                                               # entorno + dependencias
uv run pytest -q                                      # suite completa (offline)
uv run langgraph dev --host 127.0.0.1 --port 2027     # agentes (A2A)
uv run uvicorn src.api.app:app --host 127.0.0.1 --port 8820   # gateway
uv run python src/canales/web.py                       # BFF chat+voz (:8821)
uv run python src/canales/monitor.py                   # monitor (:8822)
uv run python src/canales/admin.py                     # admin CRUD (:8823)
bash deploy/localizar_env_mac.sh                       # localizar el .env del Mac (dev; solo no-secretos)
bash deploy/deploy_local_a_vps.sh                      # desplegar a la VPS (sin secretos)
```
Shell de referencia: **bash**.

---

## 12-bis. Límites del agente
Viven en [`AGENTS.md`](../../AGENTS.md) (raíz), en tres niveles —siempre / preguntá primero / nunca—.
Aquí **no se repiten**.

---

## 13. Checklist de Contribución (Definition of Done de un PR)
- [ ] Encabezado del archivo con la **Última modificación** actualizada (§4.1)
- [ ] Docstrings Objetivo/Entrada/Salida en toda función no trivial (§4.2)
- [ ] Rutas/constantes nuevas desde el entorno o el almacén de config, nunca literales dispersos (§5)
- [ ] Variables de entorno nuevas en `.env.example` **y** `deploy/tfc2.env.example`, mismo commit (§5)
- [ ] Dependencias nuevas en `pyproject.toml` **y** `requirements.txt`, sin divergir (§2.1)
- [ ] Tests agregados/actualizados y **`uv run pytest -q` en verde** (§6)
- [ ] La suite sigue corriendo **sin red ni Postgres** (§6)
- [ ] Sin secretos ni datos reales en el repo; sin datos sensibles en logs (§5, §9)
- [ ] Persistencia **sin SQLite** (PostgreSQL+InMem) para datos nuevos (§3.1)
- [ ] Respeta el **aislamiento**: puertos/servicios `tfc2-*`, PG/Redis compartidos con cuidado (§3.1, §11.1)
- [ ] Commit con propósito único y mensaje Conventional en español (§8)
- [ ] Documentación afectada actualizada (`docs/ARQUITECTURA.md`, `AGENTS.md`, este doc si cambió una regla) (§10)
- [ ] **Bitácora** actualizada (prompt/resultado/evidencia) cuando el cambio lo amerite (§10)
- [ ] Si una marca 🚧 dejó de aplicar porque el código existe **y se verificó**, se le quitó (§3)
- [ ] Si nació de un error que costó tiempo: **mecanismo** que lo detecta, no solo el arreglo (§11)
- [ ] **El PR lo mergea Ezequiel** siguiendo el protocolo de **recepción de PR** (§8.1); nadie commitea a `main` directo (§8)
- [ ] **Bitácora del PR SIEMPRE** (no "si amerita"): prompt (el PR) + respuesta documentada + evidencia, cualquiera sea el desenlace (§8.1 Paso 4)
- [ ] `<Si hay usuarios/roles (cuando exista agente_catering):>` toda ruta/acción protegida con su control (§9)

---

# Anexo — Bloques por rasgo (solo los que aplican a este proyecto)

## A. Interfaz web
- **Lógica de negocio fuera de la interfaz**: el BFF (`web.py`) solo arma HTML y llama al gateway con la
  `API_KEY` server-side; el navegador **nunca** ve la clave. Toda llamada de red va por el BFF.
- **Errores donde ocurren**, con componente común; el backend devuelve **JSON**, no HTML de depuración.
- **Cabeceras de seguridad** (`X-Frame-Options`, `nosniff`, `Referrer-Policy`) las pone el BFF; **HSTS**
  lo pone el proxy (ISPConfig).
- **La interfaz no crece más rápido que el motor**: primero robustez/trazabilidad, luego estética.

## B. Base de datos relacional (PostgreSQL)
- **Motor igual en todos los ambientes**: PostgreSQL (instancia compartida; base `tfc2`).
- **El dominio no escribe SQL crudo disperso**: pasa por los módulos de acceso (`src/memoria/bd.py`,
  `src/config/almacen.py`, `src/catalogo/bd_catalogo.py`), que encapsulan el acceso (Postgres+InMem).
- **La cadena de conexión** (`PG_DSN`) se lee de variable de entorno, declarada una sola vez.
- **DDL idempotente** (`CREATE TABLE IF NOT EXISTS`), compatible PostgreSQL+SQLite(InMem). 🚧 **Pendiente**:
  migraciones versionadas formales (hoy el esquema se crea/siembra solo).
- **Marcas de tiempo** en ISO con zona `America/Santiago`.

## D. La máquina comparte recursos con otros proyectos
> [!CAUTION]
> Vecinos en la misma VPS/instancias: **`t2c2-*`** (Tarea 2), **`recetario-*`**, y **otros proyectos en
> producción** que usan el **PostgreSQL** y el **Redis** compartidos. Sus datos **no son recuperables**.

- **Recursos reservados de este proyecto**: servicios `tfc2-*`; puertos **2027/8820/8821/8822/8823**;
  rol/base PostgreSQL **`tfc2`**; índice Redis **`tfc2_catering_rag`**; `/etc/tfc2.env`.
- **Prohibido sin excepción**: `DROP`/limpieza global en PostgreSQL/Redis, o tocar bases/índices ajenos.
  Nunca se instala ni reconfigura la instancia compartida: solo se **agrega** el rol/base/índice propios.
- **Antes de publicar un puerto nuevo se verifica que esté libre** (`ss -ltn` en el server) contra todos
  los vecinos.

## E. Componentes con LLM (Gemini)
- **Ningún componente crítico depende solo del modelo**: hay **respaldo determinista real** — A2A caído →
  **réplica local** del grafo; MCP externo caído → **servidor MCP propio** y, si tampoco, Open-Meteo
  directo (ADR-0002); **Open-Meteo caído → MET Norway** (ADR-0003); `MODELO_RESPALDO` con
  `with_fallbacks`; router con respaldo por palabras clave. **Todos verificados con el fallo real,
  no simulado**, salvo donde se diga lo contrario.
- **No confiar en el formato del modelo**: la salida se normaliza/valida (p. ej. el supervisor normaliza
  el nombre elegido; los montos salen **solo** de herramientas, nunca los escribe el LLM).
- **Testear por contrato, no por contenido** (la suite no afirma una respuesta concreta del modelo).
- **"Proveedor caído" es caso de prueba** (ver resiliencia A2A/clima).
- **El system prompt se asume descubrible**: sin secretos ni credenciales.
- **La agencia se verifica, no se supone**: lo que el agente puede disparar se enumera (fichas) y se prueba.
- **Costo de Gemini**: el monitor muestra el estado/cuota (`src/config/estado.py`).

## F. Fuentes de datos externas
- Los componentes que hablan con terceros viven **aislados** (`agente_meteorologia`, `agente_meteo_mcp`,
  `integraciones/`), para que su inestabilidad no contamine el dominio.
- **Degradación por fuente**, en dos ejes distintos que conviene no confundir:
  - **Por protocolo** (clima mundial, ADR-0002): MCP Meteosource → **servidor MCP propio** →
    Open-Meteo HTTP directo.
  - **Por fuente de datos** (todo el clima, ADR-0003): `fuentes.pronostico()` es el **punto único**
    — Open-Meteo → **MET Norway**. Devuelve la clave `fuente`, para que la degradación quede escrita.
  Cada agente captura sus excepciones y responde controlado (**no inventa datos**: eso es L6).
- **Egress necesario** (documentado en `deploy/GUIA-DESPLIEGUE-VPS.md`): `generativelanguage.googleapis.com`,
  `*.open-meteo.com`, **`api.met.no`** (respaldo del pronóstico, ADR-0003), `mcp.meteosource.com`.
  El **servidor MCP propio** no agrega egress: es local (`127.0.0.1:8824`) y sale por Open-Meteo.
