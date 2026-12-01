<!--encabezado-grupo-->
> **Archivo:** `respuestas/0002-despliegue-vps.md`
> **Objetivo:** Registro 0002 — resultado: sistema operativo con los 4 agentes en la VPS.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 1629 · **Última modificación:** 20261128 1629
<!--/encabezado-grupo-->

# Registro 0002 · Resultado — Despliegue operativo en la VPS

**Fecha:** 2026-11-28 · **Host:** server28 (web6, home `etmkuseretmk2`).

## 0. Resumen

El sistema quedó **corriendo con los 4 agentes** detrás del gateway, verificado end-to-end (una consulta
real ruteó al Agente de Cocina Chilena y respondió con el catálogo). Backend 100% en `127.0.0.1`; falta
solo la **publicación pública** por ISPConfig (`sabores.etmk.cl` / `monitorsabores.etmk.cl`).

## 1. Qué se hizo (paso a paso)

1. **Código a la VPS** — `rsync` del repo a `~/trabajofinalcurso2` (sin `.git/.venv/logs/secretos`). Se
   detectó y **eliminó** un `CREDENCIALES.txt` que se coló; el script `deploy_local_a_vps.sh` ahora lo excluye.
2. **Entorno** — `uv sync` en la VPS (venv con langgraph, FastAPI, psycopg/PostgresSaver, Gemini).
3. **Secretos** — `/etc/tfc2.env` creado desde `deploy/tfc2.env.example` (root:client1 640). Se
   completaron `GOOGLE_API_KEY` y `API_KEY` **reutilizando las de t2c2** (copiadas server-side, sin pasar
   por el chat), más `CLAVE_INICIAL` y `MONITOR_PASS`. **`PG_DSN` quedó comentada** → coordinador con
   InMemorySaver. Config no-secreta ya correcta: `A2A_BASE=:2027`, `A2A_GRAFOS_LOCALES` con los 4 agentes,
   `API_BASE=:8820`, `WEB_PORT=8821`, `MONITOR_PORT=8822`.
4. **Servicios systemd** — units `tfc2-*` instalados (el glob lo expande root: `sudo bash -c 'cp …'`,
   porque el home de web6 no es traversable por `administrator`), `daemon-reload`, `enable --now` de los
   5 en orden (`langgraph → fichas → api → web → monitor`).
5. **Verificación** — gateway, seguridad, agentes, web, monitor y una consulta real (ver evidencias).

## 2. Estado final

- **5 servicios `active`**: `tfc2-langgraph` (:2027), `tfc2-fichas`, `tfc2-api` (:8820), `tfc2-web`
  (:8821), `tfc2-monitor` (:8822).
- **Seguridad OK**: `/agentes` → 401 sin `X-API-Key`, 200 con clave.
- **4 agentes vivos**: `agente_cocinachilena`, `agente_meteorologia`, `agente_administrador`, `meteo_mcp`.
- **End-to-end OK**: `POST /consulta` → ruta `guardia_entrada → supervisor → agente_local → guardia_salida`,
  elegido *Agente de Cocina Chilena*, respuesta con el catálogo real.

## 3. Pendiente

- **Publicación pública (ISPConfig):** `sabores.etmk.cl` → `127.0.0.1:8821` y `monitorsabores.etmk.cl` →
  `127.0.0.1:8822`, con SSL Let's Encrypt + Force-HTTPS/HSTS (lo hace el administrador; ver
  `deploy/GUIA-DESPLIEGUE-VPS.md` §7).
- **Hito 2 (ROADMAP):** migrar la persistencia a PostgreSQL (rol/base `tfc2`) sin SQLite + InMem fallback.
- `SMTP_PASS` sin completar (correo deshabilitado hasta configurarlo).
- Construcción del caso catering (`agente_catering`, 3 cocinas, reglas de clima, RAG, etc.) por el ROADMAP.
