-- --8<-- encabezado-grupo
-- Archivo: deploy/sql/catalogo.sql
-- Objetivo: Esquema PostgreSQL del catálogo de catering (ingredientes + costo + recetas) estructurado.
-- Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
-- Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
-- --8<-- fin-encabezado-grupo
--
-- Se aplica en la base DEDICADA 'tfc2' de la instancia PostgreSQL COMPARTIDA (no tocar otras bases):
--   psql "postgresql://tfc2:<clave>@localhost:5432/tfc2" -f deploy/sql/catalogo.sql
-- Idempotente (CREATE TABLE IF NOT EXISTS). La carga de datos la hace tools/cargar_catalogo_pg.py
-- desde src/catalogo/datos.py (fuente única de verdad). Precios en CLP (referenciales).

-- Ingredientes: precio POR UNIDAD usada en las recetas (sin conversión); kcal por esa misma unidad.
CREATE TABLE IF NOT EXISTS ingredientes (
    nombre      TEXT PRIMARY KEY,
    unidad      TEXT    NOT NULL,
    precio_clp  NUMERIC NOT NULL,          -- costo de 1 <unidad>
    kcal        NUMERIC NOT NULL DEFAULT 0,-- kcal por 1 <unidad> (estimación)
    grupo       TEXT,                      -- carne|pollo|cerdo|pescado|marisco|lacteo|huevo|vegetal|...
    alergenos   TEXT[]  NOT NULL DEFAULT '{}'  -- gluten|soya|mani|sesamo|pescado|mariscos|lacteos|huevo
);

-- Recetas: con cocina/tipo para armar menús, y sensible_calor para las reglas de clima (C3/C4).
CREATE TABLE IF NOT EXISTS recetas (
    nombre          TEXT PRIMARY KEY,
    cocina          TEXT    NOT NULL,      -- chilena | peruana | china
    tipo            TEXT    NOT NULL,      -- entrada | fondo | acompanamiento | postre | bebida
    sensible_calor  BOOLEAN NOT NULL DEFAULT FALSE,
    porciones_base  INTEGER NOT NULL,
    descripcion     TEXT
);

-- Ítems: cantidad del ingrediente EN LA UNIDAD del ingrediente (costo = cantidad × precio_clp, escalado
-- por personas/porciones_base).
CREATE TABLE IF NOT EXISTS receta_items (
    receta      TEXT    NOT NULL REFERENCES recetas(nombre)     ON DELETE CASCADE,
    ingrediente TEXT    NOT NULL REFERENCES ingredientes(nombre) ON DELETE RESTRICT,
    cantidad    NUMERIC NOT NULL,
    PRIMARY KEY (receta, ingrediente)
);

CREATE INDEX IF NOT EXISTS idx_recetas_cocina ON recetas (cocina);
CREATE INDEX IF NOT EXISTS idx_recetas_tipo   ON recetas (tipo);
CREATE INDEX IF NOT EXISTS idx_items_receta   ON receta_items (receta);

-- Vista de apoyo para el costeo (precio ya unido al ítem).
CREATE OR REPLACE VIEW v_receta_costo AS
SELECT ri.receta, ri.ingrediente, ri.cantidad, i.unidad, i.precio_clp,
       (ri.cantidad * i.precio_clp) AS costo_base_clp
FROM receta_items ri
JOIN ingredientes i ON i.nombre = ri.ingrediente;
