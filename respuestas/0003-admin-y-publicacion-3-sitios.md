<!--encabezado-grupo-->
> **Archivo:** `respuestas/0003-admin-y-publicacion-3-sitios.md`
> **Objetivo:** Registro 0003 — resultado: app de administración y los 3 sitios públicos operativos.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 1652 · **Última modificación:** 20261128 1652
<!--/encabezado-grupo-->

# Registro 0003 · Resultado — App admin + 3 sitios publicados

**Fecha:** 2026-11-28 · **Host:** server28.

## 0. Resumen

Se construyó la **app de administración** (`tfc2-admin`, :8823) y se **publicaron los 3 sitios** en
ISPConfig con proxy + SSL + Force-HTTPS. El sistema quedó accesible públicamente en sus 3 URLs.

## 1. App de administración (`src/canales/admin.py`, :8823)

- Backoffice `stdlib http.server` con **Basic Auth**; credenciales `ADMIN_USER`/`ADMIN_PASS` con
  **fallback a `MONITOR_USER`/`MONITOR_PASS`** (duplicadas del monitor, por pedido).
- **CRUD vía la capa de datos existente** (así la migración a PostgreSQL del Hito 2 no obliga a tocar
  esta app):
  - **Allowlist / destinatarios:** listar · agregar · dar de baja.
  - **Usuarios (login):** listar · crear (con rol) · resetear clave.
  - **Config (almacén de ajustes):** listar (secretos enmascarados) · fijar/editar.
  - **Perfiles:** ver · editar (nombre/idioma/saludo).
  - **Catálogo (3 cocinas):** vista de **solo lectura** (la edición se habilita con el catálogo en
    PostgreSQL — Hito 2).
- Detalle técnico resuelto: `sys.path.insert` del root al inicio (como `monitor.py`) para importar
  `src.*` al correr `python src/canales/admin.py`.
- Probado en local: todas las vistas 200, 401 sin auth, y el CRUD (agregar destinatario / crear usuario)
  verificado.

## 2. Infraestructura del 3er sitio

- `deploy/systemd/tfc2-admin.service` (:8823). Variables `ADMIN_*` en `.env.example` y
  `deploy/tfc2.env.example`. `deploy/GUIA-DESPLIEGUE-VPS.md` actualizada: **3 servicios y 3 sitios**.
- Desplegado por `rsync`; unit instalado y `enable --now tfc2-admin` (sudo). Servicio `active`.

## 3. Publicación en ISPConfig (los 3 sitios)

Por cada sitio: **Website** (SSL + Let's Encrypt, PHP desactivado) → pestaña **Redirección** (Tipo
`proxy`, Ruta al backend local, **Rewrite HTTP to HTTPS**) → **Opciones** (HSTS).

| Sitio | Proxy a | Auth |
|---|---|---|
| `sabores.etmk.cl` | `http://127.0.0.1:8821/` | login por sesión (web) |
| `monitorsabores.etmk.cl` | `http://127.0.0.1:8822/` | Basic Auth (monitor) |
| `administrasabores.etmk.cl` | `http://127.0.0.1:8823/` | Basic Auth (= monitor) |

> Aprendizaje: el glob `tfc2-*.service` debe expandirlo **root** (`sudo bash -c 'cp …'`) porque el home
> de web6 no es traversable por `administrator`. Y la pestaña **Redirección** del sitio debe guardarse:
> si solo se crea el Website, ISPConfig sirve la página "Welcome!" por defecto (pasó con el monitor).

## 4. Estado final

- **6 servicios** `active`: langgraph (:2027), fichas, api (:8820), web (:8821), monitor (:8822),
  **admin (:8823)**.
- **3 sitios públicos** respondiendo con SSL y http→https (ver evidencias).

## 5. Pendiente

- **Reglas de desarrollo** (estándar `ingenieria`): `docs/reglas/reglas_desarrollo.md` + puntero
  `AGENTS.md`/`CLAUDE.md` + hooks/CI (siguiente registro).
- **Hito 2 (PostgreSQL, sin SQLite):** habilita el CRUD editable del catálogo en la app admin.
- Caso catering (`agente_catering`, 3 cocinas, reglas de clima, etc.) por el ROADMAP.
