<!--encabezado-grupo-->
> **Archivo:** `respuestas/0004-hito2-postgresql.md`
> **Objetivo:** Registro 0004 — resultado: persistencia migrada a PostgreSQL (sin SQLite), catálogo editable.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 1715 · **Última modificación:** 20261128 1715
<!--/encabezado-grupo-->

# Registro 0004 · Resultado — Hito 2: PostgreSQL (sin SQLite)

**Fecha:** 2026-11-28 · **Host:** server28 · base dedicada **`tfc2`** (instancia PostgreSQL compartida).

## 0. Resumen

Toda la persistencia pasó a **PostgreSQL primario + InMem fallback** (tolerancia total), **sin SQLite**:
memoria, config, usuarios y **catálogo**. El **catálogo quedó editable** desde la app de administración.
Se **activó PostgreSQL** en la VPS y se verificó end-to-end (el agente costea leyendo de PostgreSQL).

## 1. Cambios de código (por etapas, cada una commiteada)

- **A · memoria** (`src/memoria/bd.py`): reemplazado el SQLite por la versión **psycopg Postgres+InMem**
  (misma API + `estado()`). `tests/conftest.py` fuerza `PG_DSN=""` → suite hermética en InMem.
- **B · config/usuarios** (`src/config/`): nuevo helper **`almacen.py`** (Postgres primario + InMem
  fallback, DDL compatible); `ajustes.py`, `estado.py`, `usuarios.py` reescritos encima. Adiós a
  `config.sqlite`/`usuarios.sqlite`.
- **C1 · catálogo** (`src/catalogo/bd_catalogo.py`): catálogo en Postgres+InMem (ingredientes, recetas,
  ítems) con **CRUD**; se auto-siembra de `datos.py`.
- **C2 · app admin** (`src/canales/admin.py`): la vista `/catalogo` pasó de **solo lectura a CRUD**
  (alta/edición/baja de ingredientes y recetas, ítems por receta y costeo en vivo).
- **C3 · cocinachilena** (`src/agente_cocinachilena/bd_recetas.py`): **delega** en `bd_catalogo`
  (catálogo único), filtrando cocina chilena → el agente refleja lo que se edita en el admin. Sin SQLite.
- **Fix**: `bd_catalogo._resolver` resuelve el nombre de receta **sin distinguir mayúsculas y parcial**
  (como el `bd_recetas` original); antes fallaba con "pastel de choclo".

## 2. Activación en la VPS

- `createuser --pwprompt tfc2` + `createdb -O tfc2 tfc2` (rol/base dedicados en la instancia compartida;
  clave interactiva, nunca por el chat).
- `PG_DSN=postgresql://tfc2:***@localhost:5432/tfc2` en `/etc/tfc2.env`.
- Despliegue del código (rsync) + `systemctl restart` de los `tfc2-*`.

## 3. Verificación (ver evidencias)

- memoria: `backend=pg, durable=True`. config/usuarios: `pg`. catálogo: `pg`, **70 ingredientes / 40
  recetas** sembrados en PostgreSQL.
- `POST /consulta` "cuánto cuesta el pastel de choclo para 10 personas" → **Agente de Cocina Chilena**
  responde con el **desglose por ingrediente y el total**, leyendo el catálogo desde PostgreSQL.
- 6 servicios `active`; 3 sitios públicos arriba.

## 4. Pendiente

- **Reglas de desarrollo** (estándar `ingenieria`): `docs/reglas/reglas_desarrollo.md` + puntero
  `AGENTS.md`/`CLAUDE.md` + hooks/CI.
- **Caso catering** (ROADMAP): `agente_catering` (router+worker ReAct), reglas de clima C1–C8, A2A clima,
  GraphRAG, MCP Mendoza, control humano (`interrupt`), registro `ejecuciones`.
