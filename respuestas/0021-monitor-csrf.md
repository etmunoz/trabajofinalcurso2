<!--encabezado-grupo-->
> **Archivo:** `respuestas/0021-monitor-csrf.md`  
> **Objetivo:** Registro 0021 · Resultado — CSRF y aprobador del monitor  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261130 2044 · **Última modificación:** 20261130 2044
<!--/encabezado-grupo-->

# Registro 0021 · Resultado — CSRF y aprobador del monitor

**Fecha:** 2026-11-30 · Prompt: [`prompts_ejecutados/0021-monitor-csrf.md`](../prompts_ejecutados/0021-monitor-csrf.md).

## Problema
`src/canales/monitor.py` protege con **Basic Auth**, que el navegador reenvía solo también en peticiones que
inicia otro sitio. Sin token CSRF, una página cualquiera abierta por quien tiene el monitor autenticado podía:
- `POST /aprobar` → aprobar un pedido con descuento, **firmando como cualquier supervisor**: el nombre venía del
  campo `supervisor` del formulario y el gateway lo recibía como `X-Usuario`;
- `POST /config` → reemplazar `GOOGLE_API_KEY`, `API_KEY` o `SMTP_PASS`.

## Corrección
- Token CSRF por proceso (`secrets.token_urlsafe(32)`) en un input oculto de los dos formularios; todo POST sin
  él → **403** antes de tocar nada (`hmac.compare_digest`).
- El aprobador es **siempre** `SUPERVISOR_USUARIO` (servidor). Se quitó el campo editable; el panel muestra con
  qué usuario se decide. Si la variable está vacía o el N° no es numérico → **400**, sin llamar al gateway.
- El gateway sigue validando el rol con `usuarios.rol_de()`: si `SUPERVISOR_USUARIO` no es supervisor, 403.

**Límite aceptado:** el monitor tiene una sola cuenta, así que no distingue *qué* supervisor humano decide; queda
registrado como `SUPERVISOR_USUARIO`. Con cuentas por persona, el aprobador sería el usuario autenticado.

## Estado (reglas §7)
- `uv run pytest -q` → **247 passed, 10 skipped** (antes 241/10 en `main`): `tests/test_monitor_csrf.py`, 6 casos
  (sin token / token adivinado / `/config` sin token → 403 sin efectos; supervisor del form ignorado; sin
  `SUPERVISOR_USUARIO` → 400; `/config` con token guarda).
- **En vivo: pendiente** de merge + deploy (`systemctl restart tfc2-monitor`). Requiere `SUPERVISOR_USUARIO`
  definido en `/etc/tfc2.env` con un usuario de rol supervisor (guía §8b paso 4).
