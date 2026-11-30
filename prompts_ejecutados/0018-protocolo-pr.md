<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0018-protocolo-pr.md`  
> **Objetivo:** Prompt 0018 — Revisar el protocolo de recepción de PR y cerrar sus huecos  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261130 1758 · **Última modificación:** 20261130 1759
<!--/encabezado-grupo-->

# Prompt 0018 — Revisar el protocolo de recepción de PR y cerrar sus huecos

**Rol:** revisor. **PM:** Ezequiel Muñoz.

## Pedido

> «revisa lo que tenemos que revisar de un PR» → y tras el informe: «tomalo en un PR».

## Qué se auditó

§8.1 (recepción de PR) contra las dos recepciones reales ya ocurridas (registros 0010 y 0016),
el DoD §13, y la guía para el equipo `docs/COMO-TRABAJAR-CON-PRS.txt` que estaba sin versionar.

## Hallazgos que motivaron este cambio

1. **Sin plantilla de PR.** El DoD vivía solo dentro de las reglas: nada lo ponía delante de
   quien abre el PR, así que se descubría recién en la revisión.
2. **Dos listas distintas.** La guía del equipo pedía 8 puntos; el DoD §13 tiene 17. Encabezado
   §4.1 y docstrings §4.2 tenían **0 menciones** en la guía: dos causas probables de devolución
   que nunca se les contaban. Y al revés, la guía exigía la paridad `pyproject`↔`requirements`
   que **no estaba** en el DoD (es regla §2.1).
3. **§4.1 ambigua fuera de los `.py`**, y por eso su punto del DoD no era verificable. Medido:
   105 archivos con los 6 campos, 79 con bloque incompleto, 18 sin bloque.
4. **El archivo nuevo de la guía no cumplía la regla recién estandarizada** (sin encabezado) y
   estaba sin versionar.
5. Menor: §8.1 nombraba los chequeos del CI por el id del job, no como se ven en la UI.

## Fuera de alcance, a propósito

- **No se reescribieron los 69 archivos** de deuda histórica de encabezados. Tocar la bitácora
  de registros cerrados les pondría una fecha de modificación que no ocurrió. Queda declarada
  con su cifra y el `pre-commit` la corrige a medida que cada archivo se vuelva a tocar.
- **No se tocó el PR #3** (`feat/agente-catering`), que estaba abierto en paralelo.
