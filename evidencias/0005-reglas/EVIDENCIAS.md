<!--encabezado-grupo-->
> **Archivo:** `evidencias/0005-reglas/EVIDENCIAS.md`
> **Objetivo:** Registro 0005 — evidencias de las reglas de desarrollo + puntero.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 1726 · **Última modificación:** 20261128 1726
<!--/encabezado-grupo-->

# Registro 0005 · Evidencias — Reglas + puntero

## E1 · Archivos producidos

```
docs/reglas/reglas_desarrollo.md   (normativo; §0–§13 + Anexos A/B/D/E/F)
AGENTS.md                           (puerta: orden de lectura + límites + dónde está cada cosa)
CLAUDE.md                           (@AGENTS.md — sin contenido propio)
docs/adopcion_ingenieria.md         (pasos 0,1,3 hechos; 2,4 anotados)
```

## E2 · Puntero resuelve y no duplica

- `AGENTS.md` apunta a `docs/reglas/reglas_desarrollo.md` (existe) y a los docs de contexto.
- `CLAUDE.md` = `@AGENTS.md` (no hay dos documentos con las mismas reglas → no divergen).
- La sección "Reglas de ingeniería" declara el plugin `ingenieria@etmunoz` (vía de acceso real).

## E3 · Reglas verificadas contra el código (no contra la memoria)

- Arquitectura de módulos (§3) ↔ `src/` real (coordinador, agentes, catalogo, memoria, config, api,
  canales, integraciones, rag, fichas).
- Persistencia PostgreSQL+InMem ↔ `src/memoria/bd.py`, `src/config/almacen.py`, `src/catalogo/bd_catalogo.py`.
- Comandos (§12) ↔ `pyproject.toml` / units `tfc2-*` / puertos 2027/8820/8821/8822/8823.

## E4 · Suite sigue verde (no se rompió nada)

```
uv run pytest -q  ->  161 passed, 10 skipped   (2026-11-28)
```

## E5 · Trampas registradas (§11.1 de las reglas)

Nombre de receta case-sensitive (fix `_resolver`); `langgraph.json`+checkpointer; `.env`/CREDENCIALES al
deploy; glob `tfc2-*` por root en ISPConfig; pestaña Redirección sin guardar ("Welcome!"); PostgreSQL/Redis
compartidos (no `DROP`/global).
