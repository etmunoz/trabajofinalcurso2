<!--encabezado-grupo-->
> **Archivo:** `deploy/GUIA-DESPLIEGUE-VPS.md`  
> **Objetivo:** Guía paso a paso para CREAR y publicar el proyecto en la VPS (servicios, URLs, usuarios, redirecciones).  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261128 1523 · **Última modificación:** 20261203 2044
<!--/encabezado-grupo-->

# Guía de despliegue en la VPS — Trabajo Final Curso 2

Instancia **aislada** en la VPS (web6, home `etmkuseretmk2`), en
`/var/www/clients/client1/web6/home/etmkuseretmk2/trabajofinalcurso2`. **No toca** `t2c2-*` (Tarea 2)
ni `recetario-*`. Lo único **compartido** son **PostgreSQL** y **Redis** (instancias de producción usadas
por varios proyectos) → se usan con **rol/base e índice dedicados** y **sin** reconfigurar nada ajeno.

> ⚠️ **PostgreSQL es compartido con VARIOS proyectos EN PRODUCCIÓN.** Nunca se instala, detiene ni
> reconfigura la instancia. Solo se crea un **rol** y una **base** nuevos (`tfc2`). Jamás tocar bases de
> otros proyectos. Lo mismo para **Redis**: misma instancia, **índice propio**.

## 0. Puertos y servicios (todo en 127.0.0.1)

Verificados libres contra el server en vivo (`ss -ltn`), contra **t2c2** (2025/8796/8797/8798) y contra
**recetario** (2026/8810/8811/8812):

| Servicio systemd | Puerto | Rol |
|---|---|---|
| `tfc2-langgraph` | **2027** | `langgraph dev` con los agentes A2A. Base de todo. |
| `tfc2-fichas` | — | Vigilante: re-aplica las agent cards cuando langgraph las borra. |
| `tfc2-mcp` | **8824** | Servidor **MCP propio** de clima mundial sobre Open-Meteo (sin clave). Respaldo del MCP de Meteosource — ADR-0002. |
| `tfc2-api` | **8820** | Gateway **FastAPI** protegido por **API_KEY**. Único acceso a los agentes. |
| `tfc2-web` | **8821** | Frontend **BFF** (chat + voz, login por sesión). → publicado en `sabores.etmk.cl`. |
| `tfc2-monitor` | **8822** | Visor de **observabilidad**: registro `ejecuciones`, línea de tiempo por paso, lentitud, salud externa y auditoría. **Solo observa** (registro 0036). → `monitorsabores.etmk.cl`. |
| `tfc2-admin` | **8823** | Donde se **acciona**: CRUD de datos configurables (allowlist, usuarios, perfiles, catálogo), **aprobación de pedidos** (`/aprobaciones`) y **rotación de secretos** (`/config`). → `administrasabores.etmk.cl`. |

URLs públicas: **`sabores.etmk.cl`** (web/chat/voz), **`monitorsabores.etmk.cl`** (monitor) y
**`administrasabores.etmk.cl`** (administración).

## 0. Los dos accesos, que NO son el mismo

Esto confundió una vez y conviene tenerlo escrito, porque el error no avisa bien.

| Para qué | Cómo | Qué puede |
|---|---|---|
| **Subir código** (rsync) | `ssh etmkuseretmk2@etmk.cl` | escribe en `~/trabajofinalcurso2`. **No** puede `sudo` |
| **Reiniciar servicios** | `ssh administrator@etmk.cl` | `sudo systemctl …` |

El usuario del rsync entra como el usuario de sistema **`web6`**, y ahí `sudo` responde
`Sorry, user web6 may not run sudo on server28` — no es un problema de terminal ni de clave: ese
usuario sencillamente no está en sudoers. Reiniciar **siempre** va por `administrator`.

### La secuencia completa son TRES pasos, y ninguno implica el siguiente

Esto se olvida, y se olvida justo el día de la entrega. **`git push` no despliega nada.** El remoto
es GitHub; a la VPS el código llega por `rsync`. Son caminos distintos hacia máquinas distintas.

| # | Paso | Comando | Qué pasa si falta |
|---|---|---|---|
| 1 | Versionar | `git push` | GitHub no tiene el cambio. La VPS **sí puede tenerlo**: queda desplegado algo que no está en `main` |
| 2 | Desplegar | `bash deploy/deploy_local_a_vps.sh` | La VPS sigue con el código viejo. **Reiniciar no sirve de nada**: levanta lo mismo |
| 3 | Poner en servicio | `ssh administrator@etmk.cl` → `sudo systemctl restart …` | El archivo está en el disco pero **los procesos siguen con el anterior en memoria**: Python lee el módulo al importar, no en cada petición |

**El error típico es saltarse el 2.** Pasó el 2026-12-02: se hizo `push`, se pidió el reinicio, y los
servicios levantaron el mismo código de antes. Nada se rompe —y por eso no avisa—, simplemente no
cambia nada.

**La forma más rápida: mirar el pie de la página.** Los tres sitios muestran abajo la versión que
ese proceso tiene cargada — `versión ab97a31 · 2026-12-03 19:12`. Si no coincide con
`git rev-parse --short HEAD`, falta un paso. Y si dice `+cambios-sin-commitear`, se desplegó con el
árbol sucio: lo que corre **no** es exactamente ese commit.

El dato se congela al **importar** el módulo, no se lee en cada petición. Es deliberado: si se hace
el rsync y no se reinicia, el archivo dice la versión nueva mientras el proceso sirve la vieja, y
leerlo en vivo taparía justo el problema que este dato existe para delatar.

**Cómo comprobarlo desde la terminal**, antes de pedir el reinicio:

```bash
# ¿la VPS tiene de verdad el cambio? (cualquier cadena nueva del commit sirve)
ssh etmkuseretmk2@etmk.cl 'cd ~/trabajofinalcurso2 && grep -c "<algo del cambio>" src/<archivo>.py'

# ¿los procesos lo tomaron? (la hora de arranque debe ser POSTERIOR al rsync)
ssh etmkuseretmk2@etmk.cl 'systemctl show -p ActiveEnterTimestamp --value tfc2-web'
```

**Qué reiniciar según lo que se tocó** — no hace falta reiniciarlo todo, y `tfc2-langgraph` es el más
caro de levantar:

| Si cambió… | Reiniciar |
|---|---|
| `src/canales/web.py` (chat y voz) | `tfc2-web` |
| `src/agente_catering/**`, `src/api/**` | `tfc2-api` |
| `src/canales/sesion.py`, `src/config/usuarios.py` | `tfc2-web tfc2-monitor tfc2-admin` (los tres lo usan) |
| `src/canales/monitor.py` / `admin.py` | `tfc2-monitor` / `tfc2-admin` |
| Los especialistas A2A, `langgraph.json`, fichas | `tfc2-langgraph tfc2-fichas` |
| `src/integraciones/mcp_servidor_meteo.py` | `tfc2-mcp` |

## 1. Subir el código (desde local)

```bash
# desde el repo local:
bash deploy/deploy_local_a_vps.sh      # rsync a etmkuseretmk2@etmk.cl:trabajofinalcurso2/ (sin .env, sin bitácora)
# el Mac a veces no resuelve etmk.cl → usar IP 69.197.134.192 si el ssh falla por DNS
```
El script excluye `work/` y el video/audio en bruto: un ensayo de voz pesa más que todo el
código, y al servidor va el código, no el insumo.
En la VPS, crear el entorno:
```bash
cd ~/trabajofinalcurso2
uv sync
```

## 2. PostgreSQL — rol y base DEDICADOS (instancia COMPARTIDA, cuidado)

Toda la persistencia del proyecto (hilos/contexto de agentes + store de la app + catálogo + config +
usuarios + tabla `ejecuciones`) va a PostgreSQL, con **InMem** como respaldo si la conexión falla.
**Objetivo del proyecto: SIN SQLite.**

```bash
# como administrator (sudo). SOLO crea rol+base nuevos; NO toca lo de otros proyectos.
sudo -u postgres psql -c "CREATE ROLE tfc2 LOGIN PASSWORD 'rotar';"
sudo -u postgres psql -c "CREATE DATABASE tfc2 OWNER tfc2;"
# rotar la clave a una aleatoria (NO pasarla por el chat) y escribirla en PG_DSN de /etc/tfc2.env:
#   PG_DSN=postgresql://tfc2:<clave-rotada>@localhost:5432/tfc2
```
Con `PG_DSN` presente, el coordinador usa `PostgresSaver` (los hilos sobreviven reinicios) y el store
escribe en Postgres; si Postgres no responde, cae a memoria volátil sin romperse (ver
[`../docs/decisiones/ADR-0001-memoria-corto-plazo.md`](../docs/decisiones/ADR-0001-memoria-corto-plazo.md)).

## 3. Redis — índice propio (instancia COMPARTIDA)

Se usa el Redis del server (`redis://localhost:6379`, sin clave si es local) como **vector store del RAG**,
con un **índice dedicado** para no colisionar con otros proyectos:
```
REDIS_URL=redis://localhost:6379
REDIS_INDEX=tfc2_catering_rag
```
Si el Redis exigiera clave, guardarla con `deploy/set_redis_url.sh` (no la dejes en claro).

## 4. Secretos — `/etc/tfc2.env`

```bash
sudo cp deploy/tfc2.env.example /etc/tfc2.env
sudo nano /etc/tfc2.env                                   # completar valores REALES
sudo chown root:client1 /etc/tfc2.env && sudo chmod 640 /etc/tfc2.env   # web6 (grupo client1) lo lee
```
Variables (solo **nombres**; los valores nunca al repo): `GOOGLE_API_KEY`, `MODELO`/`MODELO_RESPALDO`,
`API_KEY`, `A2A_BASE`, `A2A_GRAFOS_LOCALES`, `PG_DSN`, `RAG_BACKEND`/`REDIS_URL`/`REDIS_INDEX`,
`MCP_SERVER_METEOSOURCE`/`URL_METEO_MCP`/`MCP_BEARER_TOKEN_ENV_VAR`, `API_BASE`/`WEB_HOST`/`WEB_PORT`,
`WEB_USUARIOS`/`WEB_ADMIN`/`CLAVE_INICIAL`, `MONITOR_*`, `SMTP_*`/`MAIL_FROM`, `DESCUENTO_MAX_VENDEDOR`,
`MONTO_APROBACION`, `MAX_PASOS_REACT`, `A2A_TIMEOUT_CONN`/`A2A_TIMEOUT_READ`.

## 5. Servicios systemd

```bash
sudo cp deploy/systemd/tfc2-*.service /etc/systemd/system/
sudo systemctl daemon-reload
# arrancar EN ORDEN (langgraph primero)
sudo systemctl enable --now tfc2-langgraph
sudo systemctl enable --now tfc2-fichas
sudo systemctl enable --now tfc2-api
sudo systemctl enable --now tfc2-web
sudo systemctl enable --now tfc2-monitor
sudo systemctl enable --now tfc2-admin
```
> Si el sitio ISPConfig de `sabores.etmk.cl` resulta ser un **web distinto** de `web6`, ajustar
> `User=`, `Group=` y las rutas (`WorkingDirectory`, `HOME`, `PATH`, `ExecStart`) de los 5 units al
> usuario/ruta reales de ese sitio **antes** de instalarlos.

## 6. Usuarios que hay que crear

| Dónde | Quién / qué | Cómo |
|---|---|---|
| PostgreSQL | rol **`tfc2`** (dueño de la base `tfc2`) | `CREATE ROLE/DATABASE` del §2; rotar clave en `PG_DSN` |
| Login de los **tres** sitios (sesión) | **`ezequiel`**, `gustavo`, `fabio` (admin) · `cristobal`, `jose` (vendedores) · `monitor` (admin) · `vendedor`, `comprador` (prueba) | **Una sola tabla** `usuarios` (ADR-0004). Alta inicial con `WEB_USUARIOS`/`WEB_ADMIN`/`CLAVE_INICIAL`; después se administran en `administrasabores.etmk.cl` → Usuarios. Rol `admin` = los tres sitios con acciones; `supervisor` = chat y monitor, aprueba; `lector` = ve el monitor y la administración **sin accionar** (revisión); `user` = solo el chat |

> **Al desplegar este cambio, antes de reiniciar**, correr una vez en la VPS:
> `uv run python -m tools.usuarios_bootstrap`. Da de alta al usuario `monitor` **conservando su
> clave actual** (si no, se pierde el acceso al monitor), sube a `admin` a quienes liste
> `USUARIOS_ADMIN`, pone en `lector` a quienes liste `USUARIOS_LECTORES` (revisión: ven el monitor
> y la administración sin accionar) y crea los usuarios de prueba. Es **idempotente** y **nunca** cambia la clave de
> un usuario que ya existe. `--simular` muestra qué haría sin escribir.
>
> `MONITOR_USER`/`MONITOR_PASS` ya **no** autentican el monitor: quedan solo para ese alta.
> `ADMIN_USER`/`ADMIN_PASS` y `SUPERVISOR_USUARIO` quedaron **obsoletas**.
| Roles del caso | **`vendedor`** (cotiza, ≤10% dcto) y **`supervisor`** (aprueba 10–20% en `administrasabores.etmk.cl/aprobaciones`) | se asignan en la app (propuesta §1.1); el docente revisor entra como `vendedor` |
| Monitor y administración | **login por sesión** contra la tabla única de usuarios (ADR-0004); el rol decide qué ve y qué acciona | `MONITOR_USER`/`MONITOR_PASS` solo sirven para el alta inicial de esa cuenta |
| Correo | buzón **`sabores@etmk.cl`** (`SMTP_*`/`MAIL_FROM`) | SMTP local (Postfix) |

Credenciales de prueba para el docente: **por correo directo** a los profesores, nunca en el repo ni en
las evidencias (lo exige la pauta).

## 7. Publicación con proxy (ISPConfig) — URLs y redirecciones

Los `*.etmk.cl` resuelven por wildcard (no hay que tocar DNS). Por **cada** subdominio:

1. **Website** en ISPConfig: `sabores.etmk.cl`, `monitorsabores.etmk.cl` y `administrasabores.etmk.cl`.
2. **Redirect tipo proxy:** `sabores.etmk.cl` → `http://127.0.0.1:8821/`; `monitorsabores.etmk.cl` →
   `http://127.0.0.1:8822/`; `administrasabores.etmk.cl` → `http://127.0.0.1:8823/` (cuando `tfc2-admin` esté arriba).
3. **SSL + Let's Encrypt** en cada website.
4. **Force-HTTPS ANTES del proxy** (Options → Apache Directives), antes de la regla de proxy:
   ```apache
   RewriteEngine On
   RewriteCond %{HTTPS} off
   RewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [R=301,L]
   # HSTS: forzar HTTPS en el navegador por 1 año
   Header always set Strict-Transport-Security "max-age=31536000; includeSubDomains"
   ```
Las demás cabeceras de seguridad (`X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy`, y el
`Server`) ya las pone el BFF en `src/canales/web.py`. **El gateway (`:8820`) y los agentes (`:2027`) NO
se publican**: solo 127.0.0.1.

## 8. Verificación

```bash
curl -s http://127.0.0.1:8820/salud                                               # {"estado":"ok"}
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8820/agentes            # 401 (sin API_KEY)
curl -s -o /dev/null -w "%{http_code}\n" -H "X-API-Key: <API_KEY>" http://127.0.0.1:8820/agentes  # 200
systemctl status tfc2-langgraph tfc2-api tfc2-web tfc2-monitor tfc2-admin --no-pager
```
Luego, desde fuera: abrir `https://sabores.etmk.cl` (login) y `https://monitorsabores.etmk.cl` (monitor),
enviar una cotización y verificar que el `id_ejecucion` aparece en la tabla `ejecuciones` del monitor.

## 8b. Al desplegar `agente_catering` (PR `feat/agente-catering`, una sola vez)

```bash
cd ~/trabajofinalcurso2 && uv sync
# 1) variables nuevas en /etc/tfc2.env (ver deploy/tfc2.env.example): MODELO_TIMEOUT, MAX_PASOS_REACT,
#    DESCUENTO_MAX_VENDEDOR, MONTO_APROBACION (sin comentarios al final de la línea).
# 2) cargar el grafo (tabla propia grafo_aristas en la base tfc2) y el RAG (índice propio tfc2_catering_rag):
set -a; . /etc/tfc2.env; set +a; uv run python -m tools.cargar_catering
# 3) reiniciar: langgraph (prompt del especialista + campos nuevos de Open-Meteo), api (agente principal),
#    web (rutas /api/ejecuciones y /api/cotizaciones), monitor (visor) y admin (aprobación):
sudo systemctl restart tfc2-langgraph tfc2-api tfc2-web tfc2-monitor tfc2-admin
```

4) Crear (o pasar a) rol **`supervisor`** un usuario en `https://administrasabores.etmk.cl` → Usuarios.
   El usuario de prueba del docente queda como **vendedor**.
   **Se aprueba en `administrasabores.etmk.cl/aprobaciones`**, no en el monitor (registro 0036): el
   monitor observa y la administración acciona. Un `supervisor` entra ahí aunque no tenga el resto de
   la administración. Los formularios llevan token CSRF: tras reiniciar `tfc2-admin`, recarga el panel
   antes de decidir. La ruta vieja `/aprobar` del monitor responde **410** con el enlace a donde se movió.
5) QA en vivo desde cualquier máquina: `QA_USUARIO_CLIENTE=… QA_CLAVE_CLIENTE=… QA_USUARIO_SUPERVISOR=… QA_CLAVE_SUPERVISOR=… uv run python tools/qa_entrega.py`
   (guarda `evidencias/entrega/qa_vivo_*.json`). Eval en vivo en la VPS:
   `API_KEY=… uv run python -m tools.eval_catering --vivo http://127.0.0.1:8820 --usuario <vendedor>`.
   Las tablas nuevas (`cotizaciones`, `ejecuciones`, `grafo_aristas`) y las del checkpointer se crean solas
   (`CREATE TABLE IF NOT EXISTS`, solo en la base `tfc2`).

## 9. Egress (destinos HTTPS que el sistema debe alcanzar)

Si hay firewall de egress por defecto-deny, hay que permitir:

| Destino | Para qué | Sin esto |
|---|---|---|
| `generativelanguage.googleapis.com` | Gemini (LLM + embeddings del RAG) | el agente no razona ni el RAG indexa |
| `*.open-meteo.com` | clima: **primera** fuente y geocodificación | se cae a MET Norway |
| **`api.met.no`** | clima: **respaldo** del pronóstico (ADR-0003) | con Open-Meteo caído, **ninguna** regla climática se activa (todo C7) |
| `mcp.meteosource.com` | MCP de clima externo (requiere token) | el camino MCP sigue, por el servidor propio |

PostgreSQL, Redis y SMTP son **locales** (127.0.0.1). El **servidor MCP propio** (`tfc2-mcp`, `:8824`)
también es local y **no agrega egress**: sale por Open-Meteo. DNS saliente habilitado.

> **`api.met.no` importa más de lo que parece.** Sin ese destino el respaldo no sirve, y el día que
> Open-Meteo se sobrecargue —pasó el 2026-12-01, un 503 de horas— el sistema vuelve a quedarse sin
> ninguna regla climática. Además met.no **exige** un `METNO_USER_AGENT` identificatorio con forma
> de contacto: bloquea los genéricos. Está en `tfc2.env.example`; fijalo con el contacto del grupo.

## 10. Actualizar / detener

```bash
# actualizar código:
bash deploy/deploy_local_a_vps.sh
sudo systemctl restart tfc2-langgraph tfc2-api tfc2-web tfc2-monitor tfc2-admin tfc2-fichas
# detener (orden inverso):
sudo systemctl stop tfc2-admin tfc2-monitor tfc2-web tfc2-api tfc2-fichas tfc2-langgraph
```

## 11. Checklist de creación en la VPS

- [ ] Código subido (`deploy_local_a_vps.sh`) + `uv sync`.
- [ ] PostgreSQL: rol+base `tfc2` creados; clave rotada; `PG_DSN` en `/etc/tfc2.env`.
- [ ] Redis: `REDIS_URL` + `REDIS_INDEX=tfc2_catering_rag`.
- [ ] `/etc/tfc2.env` completo (640, root:client1).
- [ ] 5 units `tfc2-*` instalados, `enable --now`, en orden.
- [ ] Usuarios de login (`WEB_USUARIOS`/`CLAVE_INICIAL`) + roles vendedor/supervisor + monitor + buzón.
- [ ] ISPConfig: `sabores.etmk.cl` → :8821 y `monitorsabores.etmk.cl` → :8822, con SSL + Force-HTTPS + HSTS.
- [ ] Verificación (curl 401/200, ambas URLs, una cotización con su `id_ejecucion` en el monitor).
- [ ] Credenciales de prueba enviadas al docente por correo (nunca al repo).

> Esta guía describe el estado **objetivo**. El código aún está en transición (ver [`../PLAN.md`](../PLAN.md)
> §3 rewiring y §5 migración a PostgreSQL, y las dudas abiertas D1–D8). Construir eso **antes** de desplegar.
