<!--encabezado-grupo-->
> **Archivo:** `respuestas/0009-regla-recepcion-pr.md`
> **Objetivo:** Registro 0009 — resultado: regla §8.1 de recepción/revisión de PR.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 2149 · **Última modificación:** 20261128 2149
<!--/encabezado-grupo-->

# Registro 0009 · Resultado — Regla de recepción de PR (§8.1)

**Fecha:** 2026-11-28.

## 0. Resumen

Queda normado cómo Ezequiel recibe un PR antes de mergear: entender → verificar → decidir → registrar.
Cierra el flujo de equipo junto con el enforcement (registro 0008): el CI da el ✅/❌ y la §8.1 dice qué
hacer con él.

## 1. Entregable

`docs/reglas/reglas_desarrollo.md` **§8.1** — 4 pasos:
1. **Revisar qué viene**: diff completo + marcar zonas sensibles (PG/Redis compartidos, secretos, gateway,
   puertos/servicios `tfc2-*`, `deploy/`, guardrails) → revisión más estricta si toca una.
2. **¿Rompe algo?**: CI (`pruebas` + `secretos`) en ✅ como requisito; ante duda, correr la suite offline;
   pasar el DoD (§13) punto por punto.
3. **Cómo abordarlo**: **verde** → merge + deploy + verificación en vivo; **ajustes menores** → pedir
   cambios citando el DoD, no mergear; **rompe/riesgo** → no mergear, devolver con el problema y cómo
   corregir (secreto ⇒ rotar la clave). Nunca mergear con CI/suite en rojo, con secreto, ni saltando el
   aislamiento.
4. **Bitácora del merge**: `prompts_ejecutados/NNNN-pr-…` + `respuestas/NNNN-pr-…` + `evidencias/NNNN-pr-…`.

Además, el DoD §13 ahora remite al protocolo §8.1 en el ítem de merge.

## 2. Nota

La §8.1 se reimplementó porque la reescritura de `reglas_desarrollo.md` (registro 0007) la había dejado
fuera. Se mantuvo en pausa mientras esa sesión trabajaba (a pedido del PM) y se aterrizó al cerrarse.
