<!--encabezado-grupo-->
> **Archivo:** `respuestas/0007-sincronizacion-documental.md`
> **Objetivo:** Resultado del registro 0007 — qué se cambió, cómo se verificó, qué quedó pendiente.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 1830
> **Última modificación:** 20261128 2136
<!--/encabezado-grupo-->

# Salida 0007 — Sincronización documental, deps y cobertura

Prompt: [`prompts_ejecutados/0007-sincronizacion-documental.md`](../prompts_ejecutados/0007-sincronizacion-documental.md)
Evidencia: [`evidencias/0007-sincronizacion-documental/`](../evidencias/0007-sincronizacion-documental/)
Rama: `arreglos/sincronizacion-documental-y-cobertura` → **PR** (no mergeado; lo mergea el PM).

## 1. Qué se hizo

Tres commits, uno por propósito:

| Commit | Propósito |
|---|---|
| `docs:` sincronizar la documentación con el estado real | 11 archivos: los 4 docs de arquitectura + plan/roadmap/backlog + reglas + docstring del admin |
| `fix(deps):` sincronizar requirements.txt con pyproject | paridad exacta de las 24 dependencias |
| `test:` cubrir el CRUD del catálogo y el almacén | 2 archivos nuevos, 30 tests |

### 1.1. Documentación
Las piezas nacidas en el Hito 2 **no figuraban en ningún documento de arquitectura**: la app
admin (`tfc2-admin`, `:8823`, `administrasabores.etmk.cl`), `src/catalogo/` (catálogo único de
3 cocinas con CRUD) y `src/config/almacen.py`. Y los documentos afirmaban lo contrario de lo
construido: `docs/ARQUITECTURA.md` (3 veces), `README.md`, `LEAME.txt` y `ARQUITECTURA.txt`
decían que la persistencia "aún usa SQLite" y que el repo era "un clon en transición".

Se corrigió en: `docs/ARQUITECTURA.md` (diagrama Mermaid, tablas, persistencia, seguridad,
despliegue, "Última revisión"), `ARQUITECTURA.txt` (diagrama ASCII), `README.md` y `LEAME.txt`
(el estado pasa a una tabla de hitos con lo hecho y lo pendiente), `PLAN.md` (§3 cumplida,
encabezado al día, admin en la tabla de decisiones), `ROADMAP.md` (Hitos 1 y 2 ✅ con
entregable verificado, Hito 6 parcial, Hito 3 como siguiente), `docs/MEJORAS_FUTURAS.md` (§A
cerrada; D1/D4/D6 resueltas; D8 reformulada), `docs/APRENDIZAJES.md` (la lección sobre las
exclusiones del deploy estaba al revés) y `docs/adopcion_ingenieria.md` (brechas cerradas).

Dos contradicciones **dentro del propio documento de reglas**: §0 declaraba la constitución
como "🚧 Pendiente" cuando existe desde el commit siguiente, y al documento le faltaba el
encabezado de grupo que él mismo exige en §4.1. Y el docstring de `src/canales/admin.py`
seguía diciendo que el catálogo era de "solo lectura", dos commits después de volverlo editable.

### 1.2. Dependencias
`requirements.txt` divergía en `fastapi`, `uvicorn`, `langchain-redis`, `redis`, `pypdf`,
`langchain-text-splitters` y `psycopg`, y declaraba `langgraph-swarm`, que ya no está en
`pyproject.toml`. Instalar desde ahí daba un sistema sin gateway, sin RAG y sin PostgreSQL.

### 1.3. Cobertura
`bd_catalogo` expone 6 operaciones de escritura que el admin entrega a una persona
(`upsert_ingrediente`, `borrar_ingrediente`, `upsert_receta`, `set_item`, `borrar_item`,
`borrar_receta`) y no tenía **ninguna** prueba; `almacen.py`, del que dependen config, estado
y login, tampoco. 30 tests nuevos, herméticos (sobre el fallback InMem).

## 2. Archivos tocados

```
README.md  LEAME.txt  ARQUITECTURA.txt  PLAN.md  ROADMAP.md  requirements.txt
docs/ARQUITECTURA.md  docs/MEJORAS_FUTURAS.md  docs/APRENDIZAJES.md
docs/adopcion_ingenieria.md  docs/reglas/reglas_desarrollo.md
src/canales/admin.py                       (solo el docstring)
tests/test_bd_catalogo.py                  (nuevo, 15 tests)
tests/test_config_almacen.py               (nuevo, 15 tests)
prompts_ejecutados/0007-*.md  respuestas/0007-*.md  evidencias/0007-*/
```

## 3. Verificación (lo PROBADO)

| Qué | Comando | Resultado |
|---|---|---|
| Suite completa | `env -u PG_DSN uv run pytest -q` | **191 passed, 10 skipped** (desde 161) |
| Tests nuevos del catálogo | `pytest tests/test_bd_catalogo.py -q` | 15 passed |
| Tests nuevos del almacén | `pytest tests/test_config_almacen.py -q` | 15 passed |
| Paridad de dependencias | script de comparación pyproject ↔ requirements | sin sobrantes ni faltantes |
| Enlaces internos de los `.md` | barrido de `](ruta)` contra el disco | 0 roturas |
| Sintaxis Mermaid | `subgraph`/`end` balanceados, ids únicos, sin id `end` | 6/6, OK |
| UTF-8 sin BOM | barrido de los archivos tocados | sin BOM |
| Afirmaciones falsas | barrido de "usa SQLite", "clon en transición" en docs vivos | 0 (solo quedan en la bitácora histórica, que es correcto) |

Detalle con las salidas literales en
[`evidencias/0007-sincronizacion-documental/EVIDENCIAS.md`](../evidencias/0007-sincronizacion-documental/EVIDENCIAS.md).

## 4. Nivel de estado (reglas §7)

**3/3 (funciona)** para los tests y la paridad de dependencias: se corrieron y se midió la
cifra. **1/3 (valida limpio)** para la documentación: es prosa verificada contra el código por
barridos (enlaces, Mermaid, afirmaciones), no por ejecución. **No se probó en la VPS**: este
cambio no toca comportamiento, así que no requiere despliegue ni reinicio de servicios.

## 5. Pendiente

- **El `.env` LOCAL (duda D8).** El archivo no puede ir en un PR (gitignored, con secretos
  reales), pero el PR **sí lleva qué hacer con él**: la guía
  [`deploy/ENTORNO-LOCAL-MAC.md`](../deploy/ENTORNO-LOCAL-MAC.md) y el script
  [`deploy/localizar_env_mac.sh`](../deploy/localizar_env_mac.sh), que reescribe solo las claves
  no-secretas. **Lo aplica el PM** (una línea: `bash deploy/localizar_env_mac.sh`). Hasta que se
  aplique, el entorno local sigue apuntando a `tarea_2_curso_2` — ver el detalle en §6.
- **`tools/reset_evaluador.py`** quedó roto por la migración (apunta a `logs/memoria.sqlite`,
  que ya no existe): reescribir contra `src/memoria/bd.py` o retirar.
- **`src/agente_meteorologia/bd_clima.py`** sigue con `logs/clima.sqlite`: confirmar si queda
  fuera del alcance de "sin SQLite" (es caché de pronósticos, no dato de la app) o migrarlo.
- **`logs/config.sqlite`** local quedó huérfano tras la migración (tabla vacía, nadie lo lee).
- **Hito 3 (`agente_catering`)**: el primer hito que suma puntaje en la pauta. Sin empezar.

## 6. Auditoría del acoplamiento a otros proyectos (Mac)

Pedido expreso del PM: revisar si el proyecto está ligado a otro. **La VPS está correcta** —los cinco
servicios `tfc2-*` escuchan en 2027/8820/8821/8822/8823, verificado por SSH— y el **código** también
(`langgraph.json`, `fichas.py`, los defaults de `catalogo.py` y de `rag.py` apuntan a `tfc2`; en código
solo quedan comentarios de origen y 4 `tools/` heredados sin consumidor). **El único acoplamiento vivo
es el `.env` del Mac**, en seis frentes:

| # | Acoplamiento | Efecto |
|---|---|---|
| 1 | `PG_DSN` → base **`t2c2`** | Seis tablas homónimas (`conversaciones`, `destinatarios`, `despachos`, `accesos`, `eventos`, `perfiles`): **escribiría sobre los datos vivos de la Tarea 2**. Y crearía 7 tablas nuevas dentro de la base ajena. |
| 2 | `PG_DSN` → checkpointer | Usaría las tablas `checkpoints*` de la Tarea 2: hilos mezclados. |
| 3 | Puertos `8796/8797/8798` | **Ocupados ahora mismo**: la Tarea 2 está corriendo en este Mac. |
| 4 | `A2A_BASE=:2025` | Pediría los agentes a la instancia de la Tarea 2. |
| 5 | `A2A_GRAFOS_LOCALES` | Los 9 agentes, incluidos los 5 podados. |
| 6 | `SMTP_USER`/`MAIL_FROM` | Identidad de correo de la Tarea 2. |

**No hay contaminación todavía** (se verificó: la base `t2c2` no tiene ninguna tabla de este proyecto).
Se previene localizando el `.env` **antes** de levantar algo. Redis ya quedó aislado por código: el
default de `src/rag/rag.py` es `tfc2_catering_rag` (antes era `recetario_rag`, de otro proyecto, y
`cargar()` hace `dropindex(delete_documents=True)`).

### Lo que el Mac tiene, verificado

PostgreSQL 16.16 (Homebrew) **corriendo** en `127.0.0.1:5432` con `pg_hba` en `trust` → el DSN de
desarrollo va **sin clave** y no introduce un secreto nuevo. Falta crear el rol/base `tfc2` (existen
`postgres` y `t2c2`). **Redis no hay** (6379 libre): la guía ofrece el backend local del RAG —cero
infraestructura— o Redis en Docker (instalado, 28.1.1 + Compose, daemon detenido). Y `import mcp`
funciona, así que el gotcha de `cryptography` está resuelto y no hace falta `langgraph.local.json`.

## 7. Nota para el PM

El trailer de los commits dice `Claude Opus 5`, que es el modelo real de esta sesión;
`CONVENCIONES.md` §3 fija `Claude Opus 4.8` y los 23 commits previos lo usan. Decidí no
atribuir el trabajo a otro modelo. Si prefieres consistencia en el historial, dilo y lo
normalizo (o actualizamos la convención).
