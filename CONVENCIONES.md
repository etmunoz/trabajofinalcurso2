<!--encabezado-grupo-->
> **Archivo:** `CONVENCIONES.md`  
> **Objetivo:** Convenciones de desarrollo del Trabajo Final (encabezado de archivos + registro de prompts + commits)  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261117 1430 · **Última modificación:** 20261130
<!--/encabezado-grupo-->

# Convenciones de desarrollo — Trabajo Final · Curso 2 ("Catering Sabores de Chile")

Heredadas de `tarea_2_curso_2` (que a su vez las tomó del Taller 1, `tarea_1_curso_2`) y adaptadas.
**Todo en español (Chile)**; horarios en `America/Santiago`.

## 1. Encabezado de archivos (obligatorio)

Todo archivo que generemos y que admita comentarios (`.py`, `.md`, `.html`, `.sh`, `.ps1`, `.toml`,
`.txt`, `.env.example`, `.gitignore`, `.ipynb`) lleva al inicio un encabezado con estos campos:

- **Archivo:** ruta del archivo en el repo.
- **Objetivo:** para qué sirve el archivo (una línea).
- **Proyecto:** `Trabajo Final Curso 2 — "Catering Sabores de Chile".` (en código; ver reglas §4.1).
- **Grupo del curso:** `Fabio Durán - Gustavo Reyes - Ezequiel Muñoz`.
- **Creación:** fecha de creación en formato `yyyymmdd HHMM` (hora de Santiago).
- **Última modificación:** fecha de última modificación en formato `yyyymmdd HHMM` (hora de Santiago).

### Formato según el tipo de archivo

En archivos con comentarios de almohadilla (`.py`, `.toml`, `.txt`, `.sh`, `.ps1`, `.env.example`,
`.gitignore`):

```text
# --8<-- encabezado-grupo
# Archivo: <ruta>
# Objetivo: <una línea>
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: <yyyymmdd HHMM>
# Última modificación: <yyyymmdd HHMM>
# --8<-- fin-encabezado-grupo
```

En archivos Markdown/HTML (`.md`, `.html`) el encabezado es **visible** al renderizar: un blockquote
entre centinelas HTML invisibles `<!--encabezado-grupo-->` … `<!--/encabezado-grupo-->`:

```text
<!--encabezado-grupo-->
> **Archivo:** `<ruta>`  
> **Objetivo:** <una línea>  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** <yyyymmdd HHMM> · **Última modificación:** <yyyymmdd HHMM>
<!--/encabezado-grupo-->
```

En notebooks (`.ipynb`) ese mismo bloque va como primera celda Markdown. En archivos con frontmatter
YAML va DENTRO del frontmatter como comentarios `#`.

### Qué queda fuera

Los formatos que **no** admiten comentarios: `*.json` (`langgraph.json`, etc.), `uv.lock`
(autogenerado) y `.python-version` (solo la versión).

### Cómo se aplica

El encabezado se inserta y actualiza con `tools/aplicar_encabezados.py` (se portará del T1), que es
**idempotente**: conserva la fecha de **Creación** y solo refresca la de **Última modificación**.

```bash
uv run python tools/aplicar_encabezados.py           # aplica/actualiza en todo el repo
uv run python tools/aplicar_encabezados.py --check    # falla si algún archivo no tiene encabezado
```

## 2. Registro de prompts y salidas (obligatorio)

Fuente de verdad: [`docs/reglas/reglas_desarrollo.md`](docs/reglas/reglas_desarrollo.md) §10 y §8.1. Cada
cambio que lo amerite deja, con **numeración correlativa de 4 dígitos** y un tema:

- Prompt → `prompts_ejecutados/NNNN-tema.md`
- Resultado → `respuestas/NNNN-tema.md`
- Evidencia → `evidencias/NNNN-tema/EVIDENCIAS.md` (salidas de comandos, cifras)

La **respuesta** guarda: enlace al prompt, **archivos tocados**, resultado real, **estado** y
**pendientes**, separando lo probado, lo pendiente y lo simulado. (El esquema `prompt_NNN`/`salida_NNN`
del Taller 1 ya no se usa.)

## 3. Commits y ramas

- Ver reglas §8: **Conventional Commits en español** (`tipo(alcance): descripción`), un propósito por
  commit, con la línea de coautoría que corresponda a la herramienta usada.
- **Trunk-based con PR:** se trabaja en una rama y se abre un PR a `main`; **solo el PM (Ezequiel) mergea
  y despliega**. Nadie commitea ni pushea a `main` sin pedido explícito del PM.
- No se commitean secretos ni datos: `.env`, `.venv`, `logs/`, `*.sqlite`, `node_modules`, cachés y
  `.DS_Store` van en `.gitignore` (y los bloquea `hooks/pre-commit`).

## 4. Idioma, zona horaria y formato

- **Todo en español** (español de Chile): código visible, UI, mensajes de API/error, correos, docs y
  evidencias.
- **Zona horaria `America/Santiago`** en todo lo visible al usuario (el VPS corre en UTC → convertir al
  mostrar; los logs internos pueden ir en UTC pero rotulándolo).
- **Salidas bien formateadas** (Markdown/HTML con títulos, listas, tablas, énfasis y unidades CLP/°C),
  **sin alterar** cifras/unidades/condiciones (fidelidad).
