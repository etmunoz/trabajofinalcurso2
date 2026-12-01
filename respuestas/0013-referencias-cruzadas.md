<!--encabezado-grupo-->
> **Archivo:** `respuestas/0013-referencias-cruzadas.md`
> **Objetivo:** Registro 0013 — resultado: auditoría de referencias cruzadas.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 2245 · **Última modificación:** 20261128 2245
<!--/encabezado-grupo-->

# Registro 0013 · Resultado — Referencias cruzadas

**Fecha:** 2026-11-28.

## 1. Qué se hizo

- **Config calibrada** a este repo (`referencias_cruzadas.toml`): se declararon **entrypoints** (4 grafos
  A2A cargados por `langgraph.json` + 7 tools manuales) y **16 falsos positivos** uno por uno (métodos
  `http.server`/urllib). Se dejó la autodetección de carpetas de código y documentos (no se forzó, para
  no mirar media mitad del repo).
- Corridas: exploratoria (a temp) → calibrada (a `docs/referencias/`), verificando que el inventario
  fuera **plausible** (SKILL §1).

## 2. Resultado

- Inventario: **1050 objetos · 5507 aristas** (94 módulos, 681 funciones, 96 documentos). Conteo
  plausible → la herramienta sí leyó el repo.
- **0 enlaces rotos** entre documentos (`ref_rota`).
- **5 hallazgos nuevos** (confianza media, todos "código sin uso", ninguno rompe nada):
  `ejemplo_mcp_langgraph.py` (+`consultar_meteosource`), `auth.py::modo_demo`,
  `bd.py::guardar_nombre`, `bd.py::obtener_nombre`.
- **16 falsos positivos declarados** (quedan fuera del número accionable).

Consolidado (con confianza y severidad) en
[`docs/revisiones/auditoria_codigo_20261128_2244.md`](../docs/revisiones/auditoria_codigo_20261128_2244.md),
que además suma la lectura manual de los 3 scripts muertos acoplados a agentes podados.

## 3. Decisión

**No se borró nada** (regla de oro: auditar no es reparar). El retiro de código muerto va en un **PR de
limpieza aparte, con confirmación del PM**. No bloquea el `agente_catering`.
