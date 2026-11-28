<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0007-sincronizacion-documental.md`
> **Objetivo:** Prompt del registro 0007 — revisión del repo y arreglo de lo básico (documentación desfasada, deps, cobertura).
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 1830
<!--/encabezado-grupo-->

# Prompt 0007 — Revisión del repo y arreglo de lo básico

**Rol:** revisor (chat independiente del de construcción). **PM:** Ezequiel Muñoz.

## Contexto

El chat de construcción venía trabajando en paralelo. Este chat hizo cuatro revisiones
sucesivas del repositorio sin modificar nada, reportando hallazgos. El PM autorizó entonces
arreglar lo básico y abrir un PR.

## Pedido del PM (literal)

> «si hay algo que arreglar de lo básico, haces un PR para la modificación, que tenga
> consigo los prompt, resultados y evidencia, o que esa se deba generar posteriormente a la
> implementación»

## Interpretación

1. Arreglar **lo básico** (no construir caso de catering: eso es el Hito 3).
2. Abrir un **PR**, no mergear — el flujo de las reglas §8 es: los demás abren PRs, Ezequiel
   mergea y despliega.
3. Incluir **bitácora** (prompt + resultado + evidencia) **en el mismo PR**. Respuesta a la
   duda del PM: la evidencia **se genera después de implementar** (es la salida real de las
   verificaciones), pero **viaja en el mismo PR**, porque CONVENCIONES §2 y reglas §10 la
   tratan como parte del cambio y así el PR queda autoverificable.

## Alcance acordado (de los hallazgos de las revisiones)

- **Sincronización documental.** La documentación quedó 4 commits atrás del código y afirmaba
  lo contrario de lo construido ("clon en transición", "la persistencia aún usa SQLite").
  Cuatro piezas nuevas (app admin `:8823`, `src/catalogo/`, `bd_catalogo`, `almacen.py`) no
  figuraban en ningún documento de arquitectura. Incumplimiento de la regla §10.
- **`requirements.txt`** divergía de `pyproject.toml` en 7 paquetes, contra su propia regla §2.1.
- **Cobertura.** El CRUD del catálogo (6 operaciones de escritura que el admin expone a una
  persona) y el helper `almacen.py` estaban sin un solo test, contra el DoD §6.

## Fuera de alcance (y por qué)

- **El `.env` LOCAL (duda D8).** Es el hallazgo de mayor riesgo, pero está **gitignored**: no
  puede viajar en un PR. Queda documentado como abierto y activo en `MEJORAS_FUTURAS.md` §C y
  en el encabezado de `PLAN.md` §3, para que el PM lo aplique en su máquina.
- **La bitácora histórica** (`evidencias/`, `respuestas/` de los registros 0001–0006): sus
  cifras son lo que se midió en su momento; reescribirlas falsearía el registro.
- **`tools/reset_evaluador.py`** (roto por la migración) y **`bd_clima.py`** (sigue en SQLite):
  son decisiones de alcance del PM, quedan declaradas en `MEJORAS_FUTURAS.md` §A.
