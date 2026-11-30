<!--encabezado-grupo-->
> **Archivo:** `respuestas/0018-protocolo-pr.md`  
> **Objetivo:** Salida 0018 — Protocolo de PR: plantilla, listas alineadas y alcance de §4.1  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261130 1758 · **Última modificación:** 20261130 1759
<!--/encabezado-grupo-->

# Salida 0018 — Protocolo de PR: plantilla, listas alineadas y alcance de §4.1

Prompt: `prompts_ejecutados/0018-protocolo-pr.md` · Evidencia: `evidencias/0018-protocolo-pr/`
Rama: `docs/plantilla-pr-y-alcance-encabezados` → PR (no mergeado; lo mergea el PM).

## 1. Qué se hizo

| Commit | Propósito |
|---|---|
| `docs(pr):` | `.github/pull_request_template.md` con el DoD §13 en casillas |
| `higiene(encabezados):` | `--check` por 6 campos + `--staged`, conectado al `pre-commit` |
| `reglas:` | alcance de §4.1, paridad de dependencias en el DoD, §8.1 afinada, deuda declarada |
| `docs(equipo):` | la guía del equipo versionada, con encabezado y alineada con el DoD |

**La plantilla** pide lo que §8.1 va a mirar: qué cambia y **por qué**, cómo se verifica (comando
y resultado, no "ya funciona"), si toca zona sensible, el DoD completo, y lo que el diff no
muestra: qué NO se probó. Su encabezado va en comentario HTML porque su contenido pasa a ser el
cuerpo de cada PR.

**El alcance de §4.1** ahora es una tabla decidible: qué lo lleva y qué no, con el motivo de cada
exención (contenido generado, salidas crudas de comando, origen externo, punteros de una línea,
lo que se inyecta en otra superficie, lo gitignored). Eso vuelve verificable su punto del DoD.

**El mecanismo**: `--check` pasó de comprobar que el *bloque* existiera a exigir los **6 campos**,
y `--staged` mira solo lo que se va a commitear. El `pre-commit` lo corre.

## 2. Verificación (lo PROBADO)

| Qué | Resultado |
|---|---|
| Suite | `env -u PG_DSN uv run pytest -q` → **191 passed, 10 skipped** (la rama sale de `main`) |
| El hook detecta lo que debe | `.py` sin encabezado staged → **código 1**, lo nombra |
| El hook no estorba | archivos con los 6 campos → **código 0** |
| Sintaxis del hook | `bash -n hooks/pre-commit` → OK |
| Exenciones | la plantilla de PR y las salidas crudas ya no se reportan |
| Deuda histórica | **69 archivos**, desglosada por carpeta |

## 3. Lo que el propio mecanismo encontró al estrenarlo

- `docs/reglas/reglas_desarrollo.md` **no tenía `Proyecto:`** — se escribió antes de que el
  encabezado tuviera 6 campos. Corregido.
- La plantilla de PR no encajaba en la regla; de ahí la exención explícita en §4.1.

## 4. Nivel de estado (reglas §7)

**3/3** para el mecanismo: se probó que falla cuando debe y pasa cuando debe, con el código de
salida medido. **1/3** para las reglas y las guías: es prosa verificada contra el repo, no
ejecutada. **No se desplegó**: nada de esto corre en la VPS.

## 5. Pendiente

- **69 archivos** con encabezado incompleto: se corrigen al volver a tocarlos (decisión del §1).
- **Nada sella la fecha** de `Última modificación`: se escribe a mano y puede mentir. Sigue
  marcado 🚧 en §4.1.
- Sin linter ni type-check bloqueantes (`docs/adopcion_ingenieria.md`).
