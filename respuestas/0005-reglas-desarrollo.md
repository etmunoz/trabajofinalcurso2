<!--encabezado-grupo-->
> **Archivo:** `respuestas/0005-reglas-desarrollo.md`
> **Objetivo:** Registro 0005 — resultado: reglas de desarrollo + puntero, y revisión contra el estándar.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 1726 · **Última modificación:** 20261128 1726
<!--/encabezado-grupo-->

# Registro 0005 · Resultado — Reglas de desarrollo + puntero

**Fecha:** 2026-11-28.

## 0. Resumen

Se aplicó el estándar `etmunoz/ingenieria` (pasos 0/1/3): **reglas de desarrollo** escritas y verificadas
contra el código, **puerta de entrada** (`AGENTS.md`/`CLAUDE.md`) y registro de adopción. Pensado para el
flujo del equipo: compañeros abren **PRs**, Ezequiel **mergea y despliega**.

## 1. Entregables

- **`docs/reglas/reglas_desarrollo.md`** — normativo: jerarquía documental, contexto, stack, arquitectura
  de módulos (verificada contra `src/`), convenciones (encabezado del grupo conservado), config/secretos,
  pruebas (`uv run pytest -q`, offline), reporte de estado, **git/flujo de equipo (PR→merge→deploy)**,
  seguridad, planes/bitácora, **trampas que ya costaron tiempo** (§11.1), comandos, y el **DoD de un PR**.
  Bloques por rasgo conservados: **A** web, **B** PostgreSQL, **D** máquina compartida, **E** LLM,
  **F** fuentes externas. (Se borraron contenedores, escritorio, librería/CLI, portado.)
- **`AGENTS.md`** — reescrito como **puerta**: orden de lectura (reglas → contexto → manual central),
  **límites en 3 niveles** (siempre / preguntá primero / nunca), "lo mínimo que duele", "dónde está cada
  cosa", y la sección **"Reglas de ingeniería"** (plugin `ingenieria@etmunoz`).
- **`CLAUDE.md`** — una línea: `@AGENTS.md` (sin contenido propio; no diverge).
- **`docs/adopcion_ingenieria.md`** — pasos 1 y 3 marcados; 2 (hooks/CI) y 4 (estructura) anotados como
  diferido / ajustado fuera; constitución y especificación pendientes del PM.

## 2. Revisión contra el estándar (hallazgos)

**Cumple hoy:** un solo gestor (`uv`) y manifiesto; secretos fuera del repo (`.env`/`CREDENCIALES.txt`
gitignored); `.env.example` al día; suite **offline** (`161 passed, 10 skipped`); gateway como único
acceso; guardrails + respaldos deterministas (A2A→réplica local, MCP→Open-Meteo); aislamiento de recursos
compartidos; bitácora por registro.

**Brechas marcadas 🚧 (declaradas, no ocultas):**
- Sin **linter/formateador/type-check** automático (hoy revisión manual).
- Sin **mecanismo que selle/verifique la fecha** del encabezado (hoy manual).
- Sin **migraciones versionadas** de BD (el esquema se crea/siembra solo, idempotente).
- **constitución** y **especificación** formales: las define el PM (preguntas pendientes).
- **Enforcement** (hooks pre-commit/pre-push + CI en PR): acordado, pendiente.
- Roles `vendedor`/`supervisor` + bloqueos L7–L9 + aprobación humana: van con `agente_catering`.

## 3. Pendiente inmediato

- **Enforcement de PRs** (hooks + GitHub Action con `pytest` + chequeo de secretos) — para que los PRs de
  los compañeros cumplan el DoD solos.
- **Preguntas de constitución** al PM (idioma, simplicidad, quién valida "funciona", datos personales).
- Seguir con el **caso catering** (ROADMAP): `agente_catering`, reglas de clima, etc.
