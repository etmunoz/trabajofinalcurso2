# --8<-- encabezado-grupo
# Archivo: tools/cargar_catalogo_pg.py
# Objetivo: Cargar el catálogo (src/catalogo/datos.py) a PostgreSQL de forma idempotente (estructuración).
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261128 1538
# Última modificación: 20261128
# --8<-- fin-encabezado-grupo
"""Estructura el catálogo de catering en PostgreSQL desde la fuente única `src/catalogo/datos.py`.

Seguridad: PostgreSQL es una instancia COMPARTIDA con proyectos en producción. Este cargador exige
`PG_DSN` y SOLO escribe en esa base (debe ser la DEDICADA `tfc2`). Es idempotente (UPSERT). No crea la
base ni toca otras: el esquema se aplica antes con `deploy/sql/catalogo.sql`.

Uso:
    psql "$PG_DSN" -f deploy/sql/catalogo.sql     # crea el esquema (una vez)
    uv run python tools/cargar_catalogo_pg.py     # carga/actualiza los datos
    uv run python tools/cargar_catalogo_pg.py --dry-run   # solo muestra el resumen, no escribe
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src.catalogo import datos  # noqa: E402


def main() -> int:
    dry = "--dry-run" in sys.argv
    print("Catálogo:", datos.resumen())
    if dry:
        print("(dry-run) no se escribe en PostgreSQL.")
        return 0
    dsn = os.environ.get("PG_DSN", "").strip()
    if not dsn:
        print("✗ Falta PG_DSN. Define el DSN de la base DEDICADA 'tfc2' (no uses la base de otro proyecto).")
        return 1
    try:
        import psycopg  # import tardío
    except Exception as exc:  # noqa: BLE001
        print(f"✗ psycopg no disponible: {exc}. Instala con 'uv sync'.")
        return 1

    ingredientes = [
        (n, d["unidad"], d["precio_clp"], d.get("kcal", 0), d.get("grupo"), sorted(d.get("alergenos", set())))
        for n, d in datos.INGREDIENTES.items()
    ]
    recetas = [
        (n, r["cocina"], r["tipo"], bool(r["sensible_calor"]), r["porciones_base"], r.get("descripcion", ""))
        for n, r in datos.RECETAS.items()
    ]
    items = [(n, ing, cant) for n, r in datos.RECETAS.items() for ing, cant in r["items"]]

    with psycopg.connect(dsn) as con:
        with con.cursor() as cur:
            cur.executemany(
                "INSERT INTO ingredientes (nombre, unidad, precio_clp, kcal, grupo, alergenos) "
                "VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT (nombre) DO UPDATE SET "
                "unidad=EXCLUDED.unidad, precio_clp=EXCLUDED.precio_clp, kcal=EXCLUDED.kcal, "
                "grupo=EXCLUDED.grupo, alergenos=EXCLUDED.alergenos", ingredientes)
            cur.executemany(
                "INSERT INTO recetas (nombre, cocina, tipo, sensible_calor, porciones_base, descripcion) "
                "VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT (nombre) DO UPDATE SET "
                "cocina=EXCLUDED.cocina, tipo=EXCLUDED.tipo, sensible_calor=EXCLUDED.sensible_calor, "
                "porciones_base=EXCLUDED.porciones_base, descripcion=EXCLUDED.descripcion", recetas)
            # receta_items: reemplazo completo por receta (borra lo viejo y reinserta)
            cur.executemany("DELETE FROM receta_items WHERE receta=%s", [(n,) for n in datos.RECETAS])
            cur.executemany(
                "INSERT INTO receta_items (receta, ingrediente, cantidad) VALUES (%s,%s,%s) "
                "ON CONFLICT (receta, ingrediente) DO UPDATE SET cantidad=EXCLUDED.cantidad", items)
        con.commit()
    print(f"✓ Cargados {len(ingredientes)} ingredientes, {len(recetas)} recetas, {len(items)} ítems en PostgreSQL.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
