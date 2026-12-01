<!--encabezado-grupo-->
> **Archivo:** `respuestas/0026-encabezados-completar.md`  
> **Objetivo:** Resultado: los 6 campos §4.1 completos en todo el repo, sin reescribir la bitácora.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261201 · **Última modificación:** 20261201
<!--/encabezado-grupo-->

# Salida 0026 — Encabezados §4.1: de 63 pendientes a 0

## 1 · Por qué no bastaba correr la herramienta

El modo por defecto de `tools/aplicar_encabezados.py` **reconstruye el encabezado entero**:
`_quitar_encabezado_inicio()` borra el bloque viejo y `_construir()` lo rehace, regenerando el
`Objetivo:` con una heurística y poniendo `Última modificación:` **al reloj de hoy**.

Para un archivo vivo eso está bien. Para los **51 registros de bitácora** es destructivo por dos
razones distintas:

1. **Borra objetivos escritos a mano** y los reemplaza por lo que adivina una heurística.
2. **Falsea la fecha** de algo que no cambió: un registro del 2026-11-28 pasaría a decir que se
   modificó hoy.

## 2 · El modo nuevo, y la garantía que ofrece

`--completar` sólo **inserta** los campos que faltan, en el orden de §4.1, y **copia tal cual toda
línea que no sea uno de los 6 campos**. Las fechas ausentes salen de **git**: `Creación:` del
commit que dio de alta el archivo, `Última modificación:` del último que lo tocó.

Lo que lo hace revisable sin leer 61 archivos es que **ofrece una garantía comprobable con un
comando**, y la imprime al terminar:

```
$ git diff --numstat
agregadas: 121 · borradas: 0
```

**Cero borradas.** Y un segundo chequeo, por si acaso: de las 121 líneas nuevas, **121 son un
campo de encabezado**. Ninguna toca el contenido.

Si falta el `Objetivo:` o no hay bloque, no toca el archivo y lo reporta aparte: eso lo escribe
una persona. No hizo falta en ningún caso.

## 3 · El bug que encontró el primer intento

La primera versión perdía líneas. `deploy/set_redis_url.sh` tiene, **dentro** del bloque, dos
líneas de `Nota:` sobre cuándo hace falta el script, y mi función las borró: sólo copiaba las
líneas que son uno de los 6 campos.

Lo cazó la propia garantía —`git diff --numstat` marcó **2 borradas** en ese archivo— que es
exactamente para lo que estaba. Si me hubiera limitado a mirar que el `--check` pasara en verde,
esas dos líneas se iban al tacho sin que nadie lo notara.

## 4 · Un error mío, y la lección que vale escribir

Al reescribir la función hice `git checkout -- .` para partir limpio, **y eso me llevó también el
modo `--completar`, que no estaba commiteado**. El parche siguiente falló por no encontrar el
texto que esperaba, y el comando que venía después —`aplicar_encabezados.py --completar`— cayó al
**modo por defecto**, porque la bandera ya no existía. Reescribió **244 archivos**.

Se revirtió completo (`git checkout -- .`, 0 archivos modificados, bitácora idéntica a `main`) y
nada se commiteó ni se empujó. Pero la lección es la que importa:

> **Primero commitear la herramienta, después usarla.** Una bandera no commiteada no protege de
> nada: cuando desaparece, el comando no falla — hace la cosa destructiva, que es el modo por
> defecto.

Es el mismo accidente del registro 0015 (118 archivos) con otra causa. Por eso el modo nuevo
existe: para que el camino fácil sea también el seguro.

## 5 · Alcance: 61 archivos

| Qué | Cuántos | Qué se les agregó |
|---|---|---|
| **Bitácora** (`prompts_ejecutados/`, `respuestas/`, `evidencias/0001–0017`) | 51 | `Proyecto:` y las fechas **desde git** |
| **Auditorías fechadas** (`docs/revisiones/`, `docs/historicos/`) | 3 | ídem |
| **Documentos vivos** (`CONVENCIONES.md`, `constitucion.md`, `hooks/README.md`, `docs/manuales/README.md`, `.gitignore`) | 5 | ídem |
| **Scripts de despliegue** (`deploy/*.sh`) | 2 | `Grupo del curso:` y las fechas |

Los exentos siguen exentos y no se tocaron: `data/catering/recetas/` (corpus del RAG, se
regenera), `docs/referencias/` (volcados de la herramienta), `CLAUDE.md`, `docs/PROPUESTA.txt`.

## 6 · Nivel de estado (reglas §7)

**3/3.** El chequeo que antes listaba 63 archivos ahora dice:

```
$ uv run python tools/aplicar_encabezados.py --check
OK · 246 archivos con los 6 campos del encabezado.

$ env -u PG_DSN uv run pytest -q
310 passed, 10 skipped
```

Y el hook `pre-commit`, que valida §4.1 sobre lo staged, pasa a ser una barrera **real** para todo
el repositorio en vez de una que fallaba de entrada en 63 archivos. (244 al correrlo, 246 contando los dos registros de esta bitácora.)
