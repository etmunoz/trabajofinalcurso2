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

## ⏳ Lo que falta, y quién lo hace

**El reinicio de los servicios es del PM** (`web6` no tiene sudo). A diferencia del PR #2, este trae
**cambios de runtime**: sin reinicio, el código nuevo está en disco pero no en servicio.

```bash
sudo systemctl restart tfc2-langgraph tfc2-fichas tfc2-api tfc2-web tfc2-monitor tfc2-admin
```

Con los servicios arriba queda por tomar la verificación en vivo, que cierra tanto este registro como
las columnas «En vivo» de `evidencias/entrega/EVIDENCIAS.md`: `curl` 401/200 al gateway, una cotización
end-to-end con su `id_ejecucion` visible en el monitor, y `tools/qa_entrega.py` con `QA_USUARIO`/
`QA_CLAVE` (las tiene el PM; no pasan por el chat).

## Nivel de estado (reglas §7)

**3/3** para lo verificado antes del merge y para la llegada del código a la VPS (hay cifra y comando
en la evidencia). **0/3 para «funciona en vivo»**: no se ha observado el sistema nuevo corriendo,
porque falta el reinicio. No se declara lo contrario.
