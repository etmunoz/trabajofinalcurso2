<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0015-estandarizar-encabezados.md`
> **Objetivo:** Registro 0015 — prompt ejecutado: PR para estandarizar los encabezados (§4.1).
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 2259 · **Última modificación:** 20261128 2259
<!--/encabezado-grupo-->

# Registro 0015 · Prompt ejecutado — PR: estandarizar encabezados

**Fecha:** 2026-11-28 · **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".

## Instrucción del usuario (PM)

- Canon del encabezado (decisión): **6 campos, con `Proyecto:`**.
- «arma un PR para el arreglo de la documentación que descubriste que no estaba en forma estándar como
  dice reglas de desarrollo.»

## Alcance ejecutado

Rama `docs/encabezados-estandar`. Se estandarizó el encabezado §4.1 a **6 campos** en todo el código y en
los docs que no lo tenían. Cambios:
- **`tools/aplicar_encabezados.py`**: ahora genera el campo `Proyecto:` (antes 5 campos → habría borrado
  `Proyecto:` en cada corrida). Alinea la herramienta con el canon.
- **86 archivos `.py`**: se agregó `Proyecto:` (y `Última modificación` donde faltaba); 7 recibieron
  encabezado completo nuevo (6 `__init__.py` + `tools/qa_entrega.py`). Se **preservó** Objetivo y Creación;
  `Última modificación` quedó en 20261128 solo en los archivos realmente modificados.
- **3 docs**: `ARQUITECTURA.txt`, `LEAME.txt` (encabezado hash 6 campos) y `docs/adopcion_ingenieria.md`
  (blockquote, como sus hermanos en `docs/`).

Fuera de alcance (otro PR): docstrings faltantes (§4.2), partir `web.py` (§4.4), retiro de código muerto.

Resultado en [`respuestas/0015-estandarizar-encabezados.md`](../respuestas/0015-estandarizar-encabezados.md);
evidencia en [`evidencias/0015-encabezados/EVIDENCIAS.md`](../evidencias/0015-encabezados/EVIDENCIAS.md).
