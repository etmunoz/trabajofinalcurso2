<!--encabezado-grupo-->
> **Archivo:** `deploy/ENTORNO-LOCAL-MAC.md`
> **Objetivo:** Localizar el `.env` del Mac para correr el proyecto en modo DESARROLLO sin tocar `tarea_2_curso_2`.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 1900 · **Última modificación:** 20261128 1900
<!--/encabezado-grupo-->

# Entorno local (Mac) — localizar el `.env` para modo desarrollo

> **El `.env` no se versiona** (está en `.gitignore` y contiene secretos reales). Este documento dice
> **qué hacer con el que ya existe en el Mac**: qué cambiar, qué dejar intacto y cómo cubrir lo que al
> Mac le falta. El script [`localizar_env_mac.sh`](localizar_env_mac.sh) aplica los cambios no-secretos.
>
> **La VPS no se toca.** Allí ya está estructurado y corriendo: `tfc2-langgraph` (2027), `tfc2-api`
> (8820), `tfc2-web` (8821), `tfc2-monitor` (8822) y `tfc2-admin` (8823), con `/etc/tfc2.env`. Esta guía
> es **solo para el Mac**. Para la VPS: [`GUIA-DESPLIEGUE-VPS.md`](GUIA-DESPLIEGUE-VPS.md).

## 1. El problema: el `.env` del clon sigue siendo el de `tarea_2_curso_2`

El clon se trajo el `.env` de `tarea_2_curso_2` tal cual (PLAN §2, duda **D8**). El código ya está
aislado —`langgraph.json`, `src/fichas.py` y los defaults de `catalogo.py` y `rag.py` apuntan a `tfc2`—
pero **el `.env` sobrescribe esos defaults** y vuelve a apuntar todo a la Tarea 2.

**Verificado en este Mac el 2026-11-28:** `tarea_2_curso_2` está **corriendo** (procesos en 2025, 8796,
8797 y 8798). No es un riesgo teórico.

| # | Acoplamiento | Qué pasa si se levanta el proyecto así |
|---|---|---|
| 1 | `PG_DSN` → base **`t2c2`** | **El más grave.** Seis tablas tienen el mismo nombre en los dos proyectos (`conversaciones`, `destinatarios`, `despachos`, `accesos`, `eventos`, `perfiles`): este repo **escribiría sobre los datos vivos de la Tarea 2**. Agregar un destinatario aquí lo mete en **su** allowlist de correo. Y crearía 7 tablas nuevas (`config`, `usuarios`, `recetas`, `ingredientes`, `receta_items`, `estado`, `_ping`) **dentro de la base ajena**. |
| 2 | `PG_DSN` → checkpointer | El `PostgresSaver` del coordinador usaría las tablas `checkpoints*` de la Tarea 2: hilos de conversación mezclados. |
| 3 | Puertos `8796/8797/8798` | **Ocupados ahora mismo** por la Tarea 2 → el arranque falla con `Address already in use`, o peor, el BFF habla con **su** gateway. |
| 4 | `A2A_BASE=:2025` | Pide los agentes a la instancia de `langgraph dev` de la Tarea 2, no a la propia. |
| 5 | `A2A_GRAFOS_LOCALES` con 9 agentes | Incluye los **5 podados** (`viajes`, `reiki`, `machinelearning`, `bioinformatica`, `mlbioinformatica`): el catálogo intenta resolver agent cards de grafos que ya no existen. |
| 6 | `SMTP_USER`/`MAIL_FROM` = `tarea2curso2@etmk.cl` | Los correos saldrían con la identidad de la Tarea 2. |

> **Redis ya quedó aislado por código:** `REDIS_INDEX` no está en el `.env`, y el default de
> `src/rag/rag.py` es **`tfc2_catering_rag`**. (Antes era `recetario_rag`, el índice de otro proyecto,
> y `cargar()` hace `dropindex(delete_documents=True)`. Ya corregido.)

## 2. Lo que este Mac tiene (verificado, no supuesto)

| Recurso | Estado | Consecuencia |
|---|---|---|
| **PostgreSQL** | ✅ **16.16 (Homebrew) corriendo** en `127.0.0.1:5432`, servicio `postgresql@16` | No hace falta Docker para la BD |
| Autenticación | `pg_hba.conf` = **`trust`** en local y `127.0.0.1` | El DSN de desarrollo **no necesita clave** → sin secretos |
| Bases existentes | `postgres`, **`t2c2`** | `t2c2` es de la Tarea 2: **no tocar** |
| Roles existentes | `ezequielmunoz` (superusuario), `t2c2` | Falta crear **`tfc2`** |
| **Redis** | ❌ **no hay** (6379 libre) | Dos salidas: backend local del RAG (§4 A) o Docker (§4 B) |
| **Docker** | Instalado (28.1.1 + Compose v2.35.1), **daemon detenido** | Solo se necesita si se quiere Redis de verdad |
| Puertos del proyecto | **2027, 8820, 8821, 8822, 8823 libres** | El bloque propio está disponible |
| Puertos vecinos | 2025, 8796, 8797, 8798 **ocupados por la Tarea 2** | No usarlos |
| `import mcp` | ✅ funciona | El gotcha de `cryptography` (APRENDIZAJES §1) está resuelto: **no** hace falta `langgraph.local.json` |
| SMTP | `SMTP_HOST=localhost` y no hay servidor | En el Mac **el envío de correo falla** (registrar destinatario sí funciona). Para probar correo de verdad: la VPS |

## 3. Paso 1 — rol y base `tfc2` en el PostgreSQL local

Con `trust` y el usuario superusuario, va sin `sudo` y sin clave:

```bash
createdb -h 127.0.0.1 tfc2 2>/dev/null || true
psql -h 127.0.0.1 -d postgres -c "CREATE ROLE tfc2 LOGIN;" 2>/dev/null || true
psql -h 127.0.0.1 -d postgres -c "ALTER DATABASE tfc2 OWNER TO tfc2;"
psql -h 127.0.0.1 -d tfc2 -c "SELECT current_database(), current_user;"
```

El DSN local queda **sin clave**: `postgresql://tfc2@127.0.0.1:5432/tfc2`. Las tablas se crean solas
(`CREATE TABLE IF NOT EXISTS`) y el catálogo se siembra en el primer uso desde `src/catalogo/datos.py`.

> Si prefieres **cero infraestructura**: deja `PG_DSN` vacío y todo corre en **InMem** (el fallback del
> ADR-0001). Funciona, pero no persiste entre reinicios. Es la opción `--pg inmem` del script.

## 4. Paso 2 — Redis para el RAG: dos opciones

### A. Sin Redis (recomendado para desarrollo)
`src/rag/rag.py` tiene un **backend local** que calcula los embeddings una vez y los persiste a
`logs/rag.json`, sin servidor.

```
RAG_BACKEND=local
# REDIS_URL=...   <- debe quedar COMENTADO
```

> ⚠️ **Gotcha:** no basta con `RAG_BACKEND=local`. `rag.py` fuerza el backend `redis` si hay un
> `REDIS_URL` real, **aunque** `RAG_BACKEND` diga `local` (ver la lógica de `BACKEND` en
> `src/rag/rag.py`). Hay que **comentar** `REDIS_URL`. El script lo hace (comenta, no borra: el valor
> se conserva para cuando se quiera volver a Redis).

### B. Con Redis en Docker (fidelidad con la VPS)
```bash
open -a Docker                       # arrancar el daemon y esperar que quede listo
docker run -d --name tfc2-redis -p 6379:6379 redis:7-alpine
docker exec tfc2-redis redis-cli ping    # -> PONG
```
y en el `.env`:
```
RAG_BACKEND=redis
REDIS_URL=redis://localhost:6379
REDIS_INDEX=tfc2_catering_rag
```
Para apagarlo: `docker stop tfc2-redis` (y `docker rm tfc2-redis` si no se va a reusar).

> **Nunca** apuntar el RAG de desarrollo al Redis remoto compartido con `reiniciar=True`: `cargar()`
> hace `dropindex(delete_documents=True)` sobre el índice configurado.

## 5. Paso 3 — localizar el `.env`

```bash
bash deploy/localizar_env_mac.sh              # PG local + RAG local (por defecto)
bash deploy/localizar_env_mac.sh --pg inmem   # sin PostgreSQL (todo en memoria)
bash deploy/localizar_env_mac.sh --rag docker # Redis en Docker en vez del backend local
bash deploy/localizar_env_mac.sh --dry-run    # mostrar qué cambiaría, sin escribir
```

El script **respalda** el `.env` antes de tocarlo, **solo** reescribe las claves no-secretas de la tabla
de abajo, **no imprime ningún valor secreto** y es idempotente.

### Qué cambia y qué NO se toca

| Variable | Antes (Tarea 2) | Después (local tfc2) | ¿Secreto? |
|---|---|---|---|
| `A2A_BASE` | `http://127.0.0.1:2025` | `http://127.0.0.1:2027` | no |
| `A2A_GRAFOS_LOCALES` | los 9 agentes | `agente_meteorologia,agente_cocinachilena,agente_administrador,meteo_mcp` | no |
| `API_BASE` | `http://127.0.0.1:8796` | `http://127.0.0.1:8820` | no |
| `WEB_PORT` | `8797` | `8821` | no |
| `MONITOR_PORT` | `8798` | `8822` | no |
| `ADMIN_HOST` / `ADMIN_PORT` | — | `127.0.0.1` / `8823` | no |
| `PG_DSN` | `…@localhost/t2c2` | `postgresql://tfc2@127.0.0.1:5432/tfc2` (sin clave) | **ya no** |
| `RAG_BACKEND` | `redis` | `local` (o `redis` con `--rag docker`) | no |
| `REDIS_URL` | Redis Cloud compartido | **comentado** (o `redis://localhost:6379`) | sí → se conserva comentado |
| `REDIS_INDEX` | ausente | `tfc2_catering_rag` | no |
| `MAIL_FROM` / `SMTP_USER` | `tarea2curso2@etmk.cl` | `sabores@etmk.cl` | no |
| `MODELO_RESPALDO` | ausente | `gemini-3.5-flash` | no |

**Intactos** (el script no los menciona siquiera): `GOOGLE_API_KEY`, `API_KEY`, `SMTP_PASS`,
`CLAVE_INICIAL`, `MONITOR_PASS`, `MCP_BEARER_TOKEN_ENV_VAR`, `WEB_USUARIOS`, `WEB_ADMIN`, `MODELO`,
`MCP_SERVER_METEOSOURCE`, `URL_METEO_MCP`.

## 6. Paso 4 — levantar en modo desarrollo

Cinco procesos, cada uno en su terminal, **en este orden** (los demás esperan a `langgraph`):

```bash
uv run langgraph dev --no-browser --host 127.0.0.1 --port 2027   # 1) agentes A2A
uv run uvicorn src.api.app:app --host 127.0.0.1 --port 8820      # 2) gateway
uv run python src/canales/web.py                                  # 3) chat + voz  -> :8821
uv run python src/canales/monitor.py                              # 4) monitor     -> :8822
uv run python src/canales/admin.py                                # 5) admin CRUD  -> :8823
```

Una vez arriba, **aplicar las agent cards** (si no, el supervisor no distingue agentes parecidos;
APRENDIZAJES §2) — y `langgraph dev` las resetea al recargar, así que en desarrollo conviene el
vigilante:

```bash
uv run python tools/configurar_fichas.py --base http://127.0.0.1:2027
uv run python tools/configurar_fichas.py --base http://127.0.0.1:2027 --vigilar   # deja corriendo
```

### Verificación

```bash
curl -s http://127.0.0.1:8820/salud                                                 # {"estado":"ok"}
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8820/agentes              # 401 (sin API_KEY)
curl -s -o /dev/null -w "%{http_code}\n" -H "X-API-Key: $(grep '^API_KEY=' .env | cut -d= -f2-)" \
     http://127.0.0.1:8820/agentes                                                   # 200
psql -h 127.0.0.1 -d tfc2 -c "\dt"                                                   # tablas propias
lsof -nP -iTCP:8796 -sTCP:LISTEN | tail -1                                           # la Tarea 2 sigue intacta
```

Chat en `http://127.0.0.1:8821/`, voz en `/voz` (Chrome/Edge), monitor en `:8822`, admin en `:8823`.

> Para capturas limpias: ventana de **incógnito**. El historial vive en el `sessionStorage` del
> navegador y el login en memoria del proceso; reiniciar el servidor no limpia el navegador
> (APRENDIZAJES §8).

## 7. Lo que NO se puede probar en el Mac

| Qué | Por qué | Dónde se prueba |
|---|---|---|
| Envío de correo | `SMTP_HOST=localhost` y no hay servidor SMTP | VPS (Postfix local) |
| Durabilidad de los hilos de cada agente | `langgraph dev` usa el runtime `inmem` — igual en Mac y VPS | requeriría `langgraph up` (Docker) |
| Las URLs públicas y el HSTS | dependen del proxy ISPConfig | VPS |
| Capturas del navegador a disco | Playwright no arranca en este Mac (APRENDIZAJES §8) | las graba el usuario |

## 8. Volver atrás

```bash
cp .env.bak.<fecha-hora> .env      # el respaldo que dejó el script
```
Y si se creó la base local: `dropdb -h 127.0.0.1 tfc2` (solo la propia; **jamás** `t2c2`).
