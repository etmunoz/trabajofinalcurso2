<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0008-enforcement-hooks-ci.md`
> **Objetivo:** Registro 0008 — prompt ejecutado: enforcement del flujo de PR (hooks + CI).
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 2143 · **Última modificación:** 20261128 2143
<!--/encabezado-grupo-->

# Registro 0008 · Prompt ejecutado — Enforcement (hooks + CI)

**Fecha:** 2026-11-28 · **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".

## Instrucción del usuario (PM)

- «dale con esto» (enforcement): **Capa 1** hooks de git (pre-commit = secretos; pre-push = `pytest`),
  **Capa 2** GitHub Action (CI en PR hacia `main`, corre sin red ni secretos; secret-scan opcional), y la
  **branch protection** (que la activa el PM porque es ajuste de la cuenta de GitHub).
- Antes, en el mismo hilo: «necesito que tengas una regla para la recepción de los PR … que quede claro
  cómo abordarlo … estructura el prompt, genera los resultados y deja las evidencias.» → regla **§8.1** en
  `docs/reglas/reglas_desarrollo.md` (escrita; ver nota de concurrencia abajo).
- Estándar permanente: «prompts, resultados, evidencia, commitear, pushear y deployar.»

## Alcance ejecutado

- `hooks/pre-commit`, `hooks/pre-push`, `hooks/instalar.sh`, `hooks/README.md`.
- `.github/workflows/ci.yml` (jobs `pruebas` con `uv sync --locked` + `uv run pytest -q`, y `secretos`
  con las mismas firmas que el hook).
- Se probaron los hooks en caliente (bloquean secreto y `.env`; dejan pasar un cambio benigno) y el
  escaneo CI quedó **limpio** sobre el código desplegable (se excluyen `tests/` y `tools/`, que usan API
  keys FALSAS a propósito para probar los guardrails).

## Nota de concurrencia (importante)

Durante esta tarea **otra sesión estaba reescribiendo `docs/reglas/reglas_desarrollo.md`** (registro 0007,
sincronización documental). Para no entangle su trabajo, este commit incluye **solo archivos nuevos**
(`hooks/`, `.github/`) y esta bitácora. La regla **§8.1** quedó escrita en disco pero **se commitea aparte**
cuando esa reescritura cierre.

Resultado en [`respuestas/0008-enforcement-hooks-ci.md`](../respuestas/0008-enforcement-hooks-ci.md);
evidencia en [`evidencias/0008-enforcement/EVIDENCIAS.md`](../evidencias/0008-enforcement/EVIDENCIAS.md).
