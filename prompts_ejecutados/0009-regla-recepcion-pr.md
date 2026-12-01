<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0009-regla-recepcion-pr.md`
> **Objetivo:** Registro 0009 — prompt ejecutado: regla §8.1 de recepción/revisión de PR.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 2149 · **Última modificación:** 20261128 2149
<!--/encabezado-grupo-->

# Registro 0009 · Prompt ejecutado — Regla de recepción de PR (§8.1)

**Fecha:** 2026-11-28 · **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".

## Instrucción del usuario (PM)

- «necesito que tengas una regla para la recepción de los PR, que debe revisarse lo que viene, si rompe o
  no algo, que quede claro cómo abordarlo, luego que se estructure el prompt, y generes los resultados y
  dejes las evidencias correspondientes.»
- «La otra sesión es mía, todavía no abordes el PR.» → se mantuvo en pausa.
- «termina de implementar la regla del PR y el CI.» → se reinserta y commitea ahora.

## Contexto (por qué se reimplementó)

La §8.1 se había escrito antes, pero vivía en `docs/reglas/reglas_desarrollo.md`, que **otra sesión del PM
reescribió a fondo** (registro 0007). Al cerrarse esa reescritura y limpiarse el working tree, la §8.1
**no sobrevivió**. Se reimplementó sobre la versión vigente del archivo, citando ahora el **CI** (ya
existente, registro 0008) como barrera real.

## Alcance ejecutado

- `docs/reglas/reglas_desarrollo.md` §8.1 — protocolo en 4 pasos: (1) revisar qué viene y marcar zonas
  sensibles, (2) verificar con CI + suite + DoD, (3) clasificar y actuar (verde / ajustes / rechazo con
  cómo corregir), (4) estructurar prompt + resultados + evidencias del merge.
- DoD §13 — el ítem de merge ahora apunta al protocolo §8.1.

Resultado en [`respuestas/0009-regla-recepcion-pr.md`](../respuestas/0009-regla-recepcion-pr.md);
evidencia en [`evidencias/0009-regla-pr/EVIDENCIAS.md`](../evidencias/0009-regla-pr/EVIDENCIAS.md).
