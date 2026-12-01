<!--encabezado-grupo-->
> **Archivo:** `evidencias/0007-sincronizacion-documental/EVIDENCIAS.md`
> **Objetivo:** Evidencia del registro 0007 — salidas reales de las verificaciones del PR.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 1830
> **Última modificación:** 20261128 2136
<!--/encabezado-grupo-->

# Evidencias 0007 — Sincronización documental, deps y cobertura

Prompt: [`prompts_ejecutados/0007-sincronizacion-documental.md`](../../prompts_ejecutados/0007-sincronizacion-documental.md)
Resultado: [`respuestas/0007-sincronizacion-documental.md`](../../respuestas/0007-sincronizacion-documental.md)

Capturado en el Mac (dev local), rama `arreglos/sincronizacion-documental-y-cobertura`,
2026-11-28 ~18:30 (America/Santiago). Todo corre **sin red y sin PostgreSQL**
(`conftest.py` fuerza `PG_DSN=""`), así que es reproducible en cualquier máquina con `uv sync`.

| # | Archivo | Qué prueba |
|---|---|---|
| 01 | [`01-suite-completa.txt`](01-suite-completa.txt) | La suite completa en verde tras los cambios |
| 02 | [`02-tests-nuevos.txt`](02-tests-nuevos.txt) | Los 30 tests nuevos, uno por uno |
| 03 | [`03-paridad-dependencias.txt`](03-paridad-dependencias.txt) | `requirements.txt` ya no diverge de `pyproject.toml` |
| 04 | [`04-enlaces-internos.txt`](04-enlaces-internos.txt) | Los 43 enlaces internos de los documentos vivos resuelven |
| 05 | [`05-mermaid.txt`](05-mermaid.txt) | El diagrama Mermaid editado es sintácticamente válido |
| 06 | [`06-afirmaciones-desfasadas.txt`](06-afirmaciones-desfasadas.txt) | Ya no quedan afirmaciones falsas en los documentos vivos, con el contraste de cómo estaban antes |
| 07 | [`07-piezas-documentadas.txt`](07-piezas-documentadas.txt) | Las piezas del Hito 2 ya figuran en los documentos de arquitectura |
| 08 | [`08-acoplamiento-env-mac.txt`](08-acoplamiento-env-mac.txt) | Auditoría del acoplamiento del `.env` del Mac a `tarea_2_curso_2`: puertos, PostgreSQL y tablas compartidas |
| 09 | [`09-prueba-script-localizar.txt`](09-prueba-script-localizar.txt) | El script de localización probado sobre una copia: secretos intactos, idempotente |

## Resumen medido

```
env -u PG_DSN uv run pytest -q       ->  191 passed, 10 skipped   (antes del PR: 161 passed, 10 skipped)
paridad pyproject <-> requirements   ->  24 = 24, sin sobrantes ni faltantes
enlaces internos (docs vivos)        ->  43 revisados, 0 roturas
Mermaid de docs/ARQUITECTURA.md      ->  subgraph=6 end=6, 25 nodos, sin ids duplicados
afirmaciones desfasadas (docs vivos) ->  0   (antes: README 2, ARQUITECTURA.md 4, MEJORAS 1)

acoplamiento del .env del Mac:
  puertos del .env (8796/97/98, 2025)  ->  OCUPADOS por tarea_2, que está corriendo
  bloque propio (2027, 8820-8823)      ->  libre en el Mac · LISTEN en la VPS (ya estructurada)
  PG_DSN del .env                      ->  base t2c2 · 6 tablas compartidas con datos vivos
  contaminación ya ocurrida            ->  ninguna (se previene localizando antes de levantar)
script localizar_env_mac.sh:
  secretos alterados                   ->  0 de 11 comparados
  idempotencia                         ->  2a corrida: "sin cambios"
  .env real del Mac                    ->  intacto (sha256 idéntico; se probó sobre una copia)
```

> Nota de método: los barridos 04 y 06 **excluyen la bitácora** (`prompts_ejecutados/`,
> `respuestas/`, `evidencias/`). No es para ocultar nada: esos archivos citan a propósito las
> frases viejas para explicar qué se corrigió, y sus cifras son el registro de lo que se midió
> en su momento. Incluirlos hacía que el barrido se encontrara a sí mismo.

## Qué NO se probó, y por qué

- **No se desplegó en la VPS ni se reiniciaron servicios.** El cambio es documentación, un
  docstring, `requirements.txt` y tests: no altera comportamiento en ejecución. Según las
  reglas §7 la documentación queda en nivel **1/3 (valida limpio)**: se verificó contra el
  código con barridos, no ejecutándola.
- **No se tocó el `.env` local (duda D8)**, que es el hallazgo de mayor riesgo pendiente: está
  gitignored y no puede viajar en un PR. Queda declarado en `MEJORAS_FUTURAS.md` §C y en el
  encabezado de `PLAN.md` §3 para que lo aplique el PM.
- **No se reescribió la bitácora histórica** (registros 0001–0006). Sus cifras
  (`161 passed`) son lo que se midió en su momento; cambiarlas falsearía el registro.
