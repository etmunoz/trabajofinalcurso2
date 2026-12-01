<!--encabezado-grupo-->
> **Archivo:** `respuestas/0006-constitucion-y-onboarding-equipo.md`
> **Objetivo:** Registro 0006 — resultado: constitución escrita + material de onboarding del equipo.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 1804 · **Última modificación:** 20261128 1804
<!--/encabezado-grupo-->

# Registro 0006 · Resultado — Constitución + onboarding del equipo

**Fecha:** 2026-11-28.

## 0. Resumen

El PM respondió las cuatro preguntas de constitución; se escribió
`docs/requerimientos/constitucion.md` (4 principios + alcance del admin). Se preparó el **mensaje de
onboarding** para los compañeros (flujo PR→merge, estado detallado, faltantes) y se actualizó el archivo
privado `CREDENCIALES.txt` con las claves verificadas en vivo para las 3 URLs.

## 1. Entregables

- **`docs/requerimientos/constitucion.md`** — P1 español · P2 simplicidad (manda la pauta) · P3 validable
  sin leer código (grupo) · P4 datos personales sin régimen especial · + alcance de la administración.
- **`AGENTS.md`** — constitución agregada al orden de lectura (ahora 1º) y a "dónde está cada cosa".
- **`docs/adopcion_ingenieria.md`** — constitución marcada hecha; especificación pendiente.
- **`CREDENCIALES.txt`** (gitignorado, NO al repo ni al VPS) — 3 URLs con claves reales verificadas.
- **Mensaje de onboarding** para el equipo (entregado al PM en el chat; flujo de ramas/PR + estado).

## 2. Flujo de equipo acordado (queda asentado)

- Compañeros trabajan en **ramas paralelas**; **nunca** empujan a `main`.
- Pueden **proponer mejoras** a `main` vía **Pull Request**.
- **El único que mergea es el PM (Ezequiel)**, y es quien **despliega** a la VPS.

## 3. Verificación de credenciales (en vivo, VPS)

- monitor 8822 con `monitor:clave-inicial` → **200**.
- admin 8823 sin auth → **401**; con `monitor:clave-inicial` → **200** (fallback al monitor OK).
- web 8821 raíz → **302** (redirige al login).

## 4. Pendiente inmediato

- **Especificación** (`docs/requerimientos/especificacion.md`): requisitos con ID, decidido-vs-observado.
- **Enforcement de PRs** (hooks + GitHub Action): para que los PRs cumplan el DoD solos.
- **Caso catering** (ROADMAP): `agente_catering`, reglas de clima, etc.
