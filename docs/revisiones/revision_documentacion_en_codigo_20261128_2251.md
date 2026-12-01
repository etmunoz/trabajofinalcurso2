<!--encabezado-grupo-->
> **Archivo:** `docs/revisiones/revision_documentacion_en_codigo_20261128_2251.md`
> **Objetivo:** Revisión de cumplimiento de la documentación-en-código (reglas §4) en todo el repo.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 2252 · **Última modificación:** 20261128 2252
<!--/encabezado-grupo-->

# Revisión de documentación-en-código (reglas §4) — 2026-11-28 22:51

**Alcance:** 95 archivos `.py` (código) y 120 `.md`/`.txt` (documentación), versionados.
**Método:** verificador determinista (encabezado §4.1, docstrings §4.2 por AST, tamaño §4.4) + lectura.
**Regla:** esto es una **revisión** → reporte, no edición. Nada se modificó. La corrección va en **PR aparte**.

## Resumen de cumplimiento

| Criterio (§4) | Cumple | Observación |
|---|---|---|
| 4.1 Encabezado de archivo | **parcial** | Desajuste plantilla↔realidad (campo `Proyecto:`), + ~10 incompletos reales. |
| 4.2 Docstrings O/E/S | **parcial** | 54 % de funciones con docstring; 28 % con formato O/E/S; 93 no triviales sin docstring. |
| 4.4 Tamaño (~500 líneas) | **casi** | 2 archivos > 500 (uno es código muerto). |
| Encabezado en docs | **parcial** | 3 docs reales sin encabezado; el resto son generados/corpus/evidencia (exentos). |

## 1. Encabezado §4.1 — hallazgo principal: la plantilla no coincide con los archivos

Hay **dos estilos** en el repo y **ninguno** calza con la plantilla de §4.1 (que pide `Proyecto:` **y**
`Última modificación`):

- **Legacy (mayoría, heredado de T2):** `Archivo · Objetivo · Grupo · Creación · Última modificación`
  → **sin `Proyecto:`**. Afecta ~70 archivos (`src/api/app.py`, `src/coordinador/*`, agentes, tests, tools…).
- **Nuevos (de esta separación):** agregan `Proyecto:` pero algunos **omiten `Última modificación`**
  (`src/catalogo/bd_catalogo.py`, `datos.py`, `src/config/almacen.py`).

> **No son ~79 defectos**: es que la regla §4.1 pide un campo que la convención real del grupo no usó.
> **Decisión del PM (recomendada): quitar `Proyecto:` de la plantilla §4.1** y dejar el canon en 5 campos
> (es lo que usa la mayoría; el `Objetivo` ya nombra el proyecto) — P2 simplicidad. Alternativa: agregar
> `Proyecto:` a ~70 archivos (mucho ruido). Con el canon decidido, una pasada deja todo alineado.

**Incompletos reales (más allá de `Proyecto:`), a corregir en cualquier caso (~10):**
- Falta `Última modificación`: `src/catalogo/bd_catalogo.py`, `src/catalogo/datos.py`, `src/config/almacen.py`, `tools/cargar_catalogo_pg.py`, `tools/generar_docs_rag.py`.
- Falta `Grupo`/`Creación`/`Última modificación`: `src/catalogo/__init__.py`, `src/rag/__init__.py`, `src/rag/rag.py`, `tests/conftest.py`.

**Sin encabezado (8):** `src/*/__init__.py` (6, vacíos o casi — se les puede poner un encabezado mínimo o
declararlos exentos por ser marcadores de paquete) y `tools/qa_entrega.py` (real: agregar encabezado).

## 2. Docstrings §4.2

- **676 funciones · 54 % con docstring · 28 % con formato Objetivo/Entrada/Salida (o Args/Returns).**
- **93 funciones no triviales (>2 sentencias) sin docstring alguno**, concentradas en:
  - `src/canales/{web,monitor,admin}.py`: helpers de render (`_vista_*`, `_html`, `_form`) y los
    `do_GET/do_POST` → son los que más faltan; conviene al menos una línea de Objetivo por handler.
  - `src/api/app.py::consulta` (14 sentencias, el endpoint principal) y `registrar_correo` — **prioritarios**.
  - Varios helpers privados (`_conn`, `_pg_connect`, `_una_vez`) y utilidades de tests.
- No se exige documentar lo trivial; sí los handlers y el endpoint del gateway.

## 3. Tamaño §4.4 (~500 líneas)

- `src/canales/web.py` — **563** líneas: candidato real a partición (separar render de lógica de proxy).
- `tools/coordinador_web.py` — **749** líneas: es **código muerto** (ver auditoría); se resuelve al retirarlo.

## 4. Documentación (.md/.txt)

- **Sin encabezado, reales (3):** `ARQUITECTURA.txt`, `LEAME.txt`, `docs/adopcion_ingenieria.md` → agregarlo.
- **Exentos (57):** `data/catering/recetas/*.md` (41, **corpus generado** por `generar_docs_rag.py`),
  `docs/referencias/*.md` (7, **generados**, "no editar a mano"), `evidencias/0007-*.txt` (9, **evidencia
  cruda**), `CLAUDE.md` (1 línea `@AGENTS.md` por diseño).

## Recomendación — plan de corrección (PR aparte, con tu OK)

1. **Decidir el canon del encabezado** (recomendado: 5 campos, sin `Proyecto:`) y actualizar §4.1.
2. Pasada de **encabezados**: completar los ~10 incompletos + los `__init__`/`qa_entrega` + los 3 docs.
   (Hay `tools/aplicar_encabezados.py`, que conviene revisar/usar para esto.)
3. **Docstrings**: priorizar `app.py::consulta`/`registrar_correo` y los handlers de `canales/`.
4. **Partir** `src/canales/web.py` (opcional, >500).
5. El `coordinador_web.py` (>500 y muerto) se va con el PR de limpieza.

Nada de esto bloquea el `agente_catering`; es higiene de documentación.
