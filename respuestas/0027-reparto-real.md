<!--encabezado-grupo-->
> **Archivo:** `respuestas/0027-reparto-real.md`  
> **Objetivo:** Resultado: el README distingue el reparto acordado de la autoría según git.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Salida 0027 — Reparto acordado vs. autoría real

## 1 · Lo primero: no había nada por fusionar

La pregunta del PM era si quedaba trabajo de sus compañeros sin pasar a `main`. **No.**

```
ramas remotas con commits fuera de main  ->  ninguna
PRs abiertas · issues                    ->  ninguna · ninguna
Fabio Durán-Verdugo                      ->  13 commits, los 13 ancestros de main
Gustavo Reyes                            ->  0 commits
```

Todo lo de Fabio entró el 2026-11-30 por los PRs #3, #5 y #6.

## 2 · El desajuste que apareció al revisar

El README atribuía a Gustavo Reyes un área concreta —delegación A2A, reglas `C1–C8`, MCP de
Meteosource, resiliencia— y en git **no tiene un solo commit**. Más aún: **no es colaborador del
repositorio**; los únicos con acceso son `etmunoz` y `hbkfabio`, así que no podría haber
commiteado aunque hubiera querido.

Su área la cubrieron otros dos: `reglas.py` y `clima.py` los escribió **Fabio**; el servidor MCP
propio y el respaldo MET Norway, **Ezequiel**.

## 3 · Cómo se corrigió, y por qué así

**No se borró a nadie ni se reescribió el acuerdo.** La tabla venía de la PROPUESTA §9 y su
encabezado ya decía «Responsabilidad **propuesta**»: es un acuerdo del grupo, fechado, no un
registro de lo hecho. Reescribirlo sería el mismo error que no cometimos con la bitácora.

Se agregó una **segunda columna**, «Lo que quedó en el repositorio», con lo que dice git, y una
nota que explica por qué están las dos y con qué comandos se comprueba:

```bash
git log --format='%an' --all | sort | uniq -c | sort -rn
git log --diff-filter=A --format='%an' -1 -- src/agente_catering/reglas.py
```

Lo medido, que es lo que respalda esa columna:

| | Commits | Líneas en `src/` | Lo introducido |
|---|---|---|---|
| **Fabio** | 13 | +2133 / −132 | los **11 archivos** de `src/agente_catering/` |
| **Ezequiel** | 88 | +7337 / −584 | `src/rag/`, catálogo, MCP propio, respaldo met.no, despliegue y bitácora |
| **Gustavo** | 0 | — | — |

**Fabio hizo más de lo que tenía asignado**, y eso quedó dicho en la tabla con esas palabras: hizo
lo suyo **y** lo de Gustavo. Corregir el README para dejar a alguien en evidencia habría sido fácil;
dejar escrito que un compañero cubrió el hueco es más útil y igual de cierto.

## 4 · Lo que esta corrección NO afirma

- **No mide esfuerzo ni aporte fuera del repositorio.** Cuenta commits y líneas, que es lo que git
  sabe. Diseño, revisión o decisiones sin commitear no aparecen, y el dato no los niega.
- **No decide nada sobre la nota ni sobre el grupo.** Eso es del PM y del docente. El README
  simplemente deja de afirmar algo que el repositorio contradice.
- **El conteo de líneas no es una medida de mérito.** Buena parte de las 7337 de Ezequiel son
  documentación, bitácora y evidencias; el núcleo del agente son las 2133 de Fabio.

## 5 · Nivel de estado (reglas §7)

**3/3.** Cada cifra de la tabla sale de un comando reproducible, listado en
[`../evidencias/0027-reparto-real/01-autoria.txt`](../evidencias/0027-reparto-real/01-autoria.txt).
Suite: **310 passed, 10 skipped**.
