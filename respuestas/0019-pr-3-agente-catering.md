<!--encabezado-grupo-->
> **Archivo:** `respuestas/0019-pr-3-agente-catering.md`  
> **Objetivo:** Registro 0019 — decisión de la revisión §8.1 del PR #3, merge, despliegue y lo pendiente.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261130 · **Última modificación:** 20261130
<!--/encabezado-grupo-->

# Registro 0019 · Resultado — PR #3 mergeado y desplegado

Prompt: [`prompts_ejecutados/0019-pr-3-agente-catering.md`](../prompts_ejecutados/0019-pr-3-agente-catering.md) ·
Evidencia: [`evidencias/0019-pr-3/EVIDENCIAS.md`](../evidencias/0019-pr-3/EVIDENCIAS.md)

## Revisión (§8.1)

- **Qué viene:** Hitos 3–7 completos. 59 archivos, +4169/−509. Es lo primero que puntúa en la pauta:
  hasta ahora el repo tenía infraestructura y persistencia, pero no el flujo de cotización.
- **Zona sensible:** sí (gateway, roles, checkpointer, `deploy/`, plantillas de entorno) → revisión
  estricta. Resultado: endpoints con `API_KEY`, `/aprobar` con rol supervisor **resuelto server-side**,
  `_rol()` que falla cerrado a vendedor, y anti-IDOR que responde 404 para no filtrar existencia.
- **¿Rompe?** No. CI ✅✅, suite **241 passed / 10 skipped**, eval **26/26**, sin conflicto, sin
  secretos, sin SQLite, paridad de dependencias OK.
- **Hallazgo con acción:** tres variables de entorno sin declarar en las plantillas (DoD §13).
  Corregido dentro del mismo PR antes de mergear (`05fc600`).
- **Clasificación: VERDE.**

## Decisión y por qué

**Merge.** Cumple el DoD, el CI está verde, no rompe y el único hallazgo se corrigió antes de entrar.
Se mergeó **antes que el PR #4** (protocolo) por decisión del PM: #3 es lo que puntúa y lo que hay que
desplegar y verificar en vivo; #4 no corre en la VPS y puede esperar un rebase si hiciera falta.

- Merge commit: **`2f31458`** (`merge_method=merge`, igual que el PR #2).
- `main` tras el merge: **241 passed, 10 skipped**.

## Qué se desplegó

`rsync` por `deploy/deploy_local_a_vps.sh`, previo **simulacro** para ver qué cambiaba: 189 entradas,
y se verificó con `grep` que **no subía** ningún `.env`, `CREDENCIALES.txt`, `*.sqlite` ni bitácora.
En la VPS: `uv sync` y una prueba de humo con el entorno real de `/etc/tfc2.env` — los seis módulos
nuevos (incluido `src.api.app`) importan sin error.

## Reinicio y verificación en vivo

El PM reinició los seis servicios (2026-11-30 21:15 UTC) y se tomó la verificación contra el
sistema corriendo, con el **modelo y el clima reales**:

- **Seguridad:** `/consulta` sin clave y con clave mala → **401**. `/aprobar` con un vendedor y
  con anónimo → **403**. Ejecución ajena → **404** (no 403, para no filtrar existencia).
- **Una sola cotización demuestra tres criterios**: enrutamiento (`router:cotizar`), ReAct con
  parada explícita (5 pasos → `parada_P1`) y delegación A2A **con efecto real** — el especialista
  devolvió llovizna 0.9 mm al 55 %, eso disparó la regla **C2** y metió la carpa como línea
  opcional en la cotización.
- **Registro:** `GET /ejecuciones/<id>` devuelve la fila con intención, herramientas,
  delegaciones, reglas aplicadas, desenlace `ok (P1)` y duración; el mismo id se ve en el monitor.
- **Publicación:** los tres sitios responden, HTTP→HTTPS 301, HSTS y cabeceras de seguridad
  puestas, certificado propio por SNI en cada subdominio.

Detalle literal en [`evidencias/0019-pr-3/02-verificacion-en-vivo.txt`](../evidencias/0019-pr-3/02-verificacion-en-vivo.txt).

## Nivel de estado (reglas §7)

**3/3 — funciona.** Se observó el sistema nuevo corriendo en producción. Antes del reinicio este
registro declaraba 0/3 en vivo; ahora hay cifra, comando y salida.

## Lo que queda anotado

- `administrasabores.etmk.cl` dio `000` desde el Mac: es el **resolver del Mac**, no el servidor
  (APRENDIZAJES §4). Con `--resolve` responde 401.
- `curl -I` (HEAD) al BFF devuelve **501**: `http.server` no implementa `do_HEAD`. Cosmético.
- Falta cerrar las columnas «En vivo» de `evidencias/entrega/EVIDENCIAS.md` para los criterios 5
  (fallo provocado) y las ampliaciones, y correr `tools/qa_entrega.py` con `QA_USUARIO`/`QA_CLAVE`.
