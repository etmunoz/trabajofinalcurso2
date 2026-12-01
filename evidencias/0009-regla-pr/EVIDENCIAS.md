<!--encabezado-grupo-->
> **Archivo:** `evidencias/0009-regla-pr/EVIDENCIAS.md`
> **Objetivo:** Registro 0009 — evidencias de la regla §8.1 de recepción de PR.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 2149 · **Última modificación:** 20261128 2149
<!--/encabezado-grupo-->

# Registro 0009 · Evidencias — Regla de recepción de PR (§8.1)

## E1 · §8.1 presente en el documento

```
$ grep -nE "8\.1|Recepción y revisión" docs/reglas/reglas_desarrollo.md
### 8.1. Recepción y revisión de un PR (lo hace Ezequiel antes de mergear)
```

## E2 · DoD §13 remite al protocolo

```
- [ ] El PR lo mergea Ezequiel siguiendo el protocolo de recepción de PR (§8.1); nadie commitea a main directo (§8)
```

## E3 · Coherencia con el enforcement (registro 0008)

La §8.1 cita el CI (`.github/workflows/ci.yml`, jobs `pruebas` + `secretos`) como la barrera que da el
✅/❌; la regla dice qué hacer con ese resultado. No se duplica el criterio: las firmas de secretos y la
suite viven en el enforcement; §8.1 es el **procedimiento humano** del merge.

## E4 · Suite (sin cambios de código)

```
uv run pytest -q  ->  161 passed, 10 skipped   (2026-11-28)
```
