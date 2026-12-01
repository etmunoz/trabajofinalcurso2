<!--encabezado-grupo-->
> **Archivo:** `respuestas/0008-enforcement-hooks-ci.md`
> **Objetivo:** Registro 0008 — resultado: enforcement del flujo de PR (hooks + CI).
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 2143 · **Última modificación:** 20261128 2204
<!--/encabezado-grupo-->

# Registro 0008 · Resultado — Enforcement (hooks + CI)

**Fecha:** 2026-11-28.

## 0. Resumen

Queda el enforcement en dos capas. **Capa 1 (local):** hooks que bloquean secretos al commitear y la suite
en rojo al pushear. **Capa 2 (GitHub):** un workflow que corre pruebas + escaneo de secretos en cada PR a
`main`. Falta solo la **branch protection** (la activa el PM; pasos abajo).

## 1. Entregables

| Archivo | Qué hace |
|---|---|
| `hooks/pre-commit` | Bloquea `.env`/`CREDENCIALES.txt`/`CLAVE-COORDINADOR.txt`/`*.sqlite` y firmas de clave (Google `AIza…`/`AQ.…`, `BEGIN … PRIVATE KEY`) en lo añadido. |
| `hooks/pre-push` | Corre `uv run pytest -q`; no deja pushear si está en rojo. |
| `hooks/instalar.sh` | `git config core.hooksPath hooks` + `chmod +x` (activación de una línea). |
| `hooks/README.md` | Qué son, cómo se activan y sus límites honestos (locales, `--no-verify`). |
| `.github/workflows/ci.yml` | Jobs `pruebas` (`uv sync --locked` + `uv run pytest -q`) y `secretos` (grep de firmas). Dispara en PR y push a `main`. |

## 2. Decisiones

- **El CI corre sin secretos**: la suite es hermética (`conftest` fuerza `PG_DSN=""`), así que GitHub no
  necesita ninguna clave. No se cargan secretos al repositorio ni al CI.
- **`tests/` y `tools/` se excluyen del escaneo de secretos**: usan API keys **falsas** a propósito para
  probar que los guardrails las ocultan; incluirlas daría falso positivo. El escaneo cubre el código
  desplegable (`src/`, `deploy/`, config, workflows).
- **Secret-scan propio (grep), no una acción externa**: cero dependencia/licencia; mismas firmas que el
  hook (una sola fuente de criterio).

## 3. Pendiente del PM — branch protection (3 pasos)

En GitHub → repo `trabajofinalcurso2` → **Settings → Branches → Add branch ruleset** (o *Add rule*) sobre
`main`:
1. **Require a pull request before merging** (nadie empuja directo a `main`).
2. **Require status checks to pass** → marcar los checks **`pruebas`** y **`secretos`**.
3. **Do not allow bypassing** (que aplique también a admins, salvo que el PM quiera saltarlo a propósito).

Hasta que esto se active, el CI informa (✅/❌) pero no **bloquea** el merge.

> **Resolución (2026-11-28):** GitHub **cobra** la branch protection (y los rulesets) en repos privados
> —ambos endpoints responden *"Upgrade to GitHub Pro or make this repository public"*—. Opciones
> ofrecidas al PM: workflow por forks (gratis), repo público (gratis), GitHub Pro (pago), o solo regla +
> CI informativo. **Decisión del PM: solo regla §8.1 + CI informativo** (no se aplica barrera de
> plataforma). El ✅/❌ del CI se ve en cada PR; hacerlo cumplir es la revisión del PM (único que mergea).

## 4. Nota de concurrencia

Otra sesión reescribía `reglas_desarrollo.md` (registro 0007). Este commit trae **solo** archivos nuevos
(`hooks/`, `.github/`) + esta bitácora. La **regla §8.1 de recepción de PR** quedó escrita en disco y se
commitea aparte al cerrar esa reescritura.
