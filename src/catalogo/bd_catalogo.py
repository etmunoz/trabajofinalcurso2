# --8<-- encabezado-grupo
# Archivo: src/catalogo/bd_catalogo.py
# Objetivo: Catálogo de catering en PostgreSQL+InMem (ingredientes/recetas/costeo) con CRUD; se siembra de datos.py.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261128
# Última modificación: 20261128
# --8<-- fin-encabezado-grupo
"""Catálogo de catering **persistente** (PostgreSQL primario + InMem fallback, vía src/config/almacen.py).

Tablas (DDL compatible con PostgreSQL y SQLite): `ingredientes`, `recetas`, `receta_items`. Si está
vacío, se **siembra** desde `src/catalogo/datos.py` (fuente inicial). A partir de ahí es **editable** por
la app de administración (alta/edición/baja de ingredientes y recetas). El costeo = `cantidad ×
precio_unitario` escalado por `personas / porciones_base` (sin conversión). Precios en CLP (referenciales).

`alergenos` se guarda como texto separado por comas (para ser compatible con ambos backends).
"""
from __future__ import annotations

from src.config import almacen
from src.catalogo import datos

DDL = [
    "CREATE TABLE IF NOT EXISTS ingredientes (nombre TEXT PRIMARY KEY, unidad TEXT NOT NULL, "
    "precio_clp REAL NOT NULL, kcal REAL NOT NULL DEFAULT 0, grupo TEXT, alergenos TEXT NOT NULL DEFAULT '')",
    "CREATE TABLE IF NOT EXISTS recetas (nombre TEXT PRIMARY KEY, cocina TEXT NOT NULL, tipo TEXT NOT NULL, "
    "sensible_calor INTEGER NOT NULL DEFAULT 0, porciones_base INTEGER NOT NULL, descripcion TEXT)",
    "CREATE TABLE IF NOT EXISTS receta_items (receta TEXT NOT NULL, ingrediente TEXT NOT NULL, "
    "cantidad REAL NOT NULL, PRIMARY KEY (receta, ingrediente))",
]
_SEMBRADO = False


def _sembrar(db) -> None:
    """Siembra el catálogo desde datos.py si la tabla de ingredientes está vacía."""
    if db.execute("SELECT COUNT(*) AS n FROM ingredientes").fetchone()["n"] > 0:
        return
    for n, d in datos.INGREDIENTES.items():
        db.execute("INSERT INTO ingredientes (nombre, unidad, precio_clp, kcal, grupo, alergenos) "
                   "VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT (nombre) DO NOTHING",
                   (n, d["unidad"], d["precio_clp"], d.get("kcal", 0), d.get("grupo"),
                    ",".join(sorted(d.get("alergenos", set())))))
    for n, r in datos.RECETAS.items():
        db.execute("INSERT INTO recetas (nombre, cocina, tipo, sensible_calor, porciones_base, descripcion) "
                   "VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT (nombre) DO NOTHING",
                   (n, r["cocina"], r["tipo"], 1 if r["sensible_calor"] else 0, r["porciones_base"],
                    r.get("descripcion", "")))
        for ing, cant in r["items"]:
            db.execute("INSERT INTO receta_items (receta, ingrediente, cantidad) VALUES (%s,%s,%s) "
                       "ON CONFLICT (receta, ingrediente) DO NOTHING", (n, ing, cant))


def _asegurar():
    """Context manager de conexión que garantiza tablas + semilla (una vez por proceso)."""
    global _SEMBRADO
    cm = almacen.conn(DDL, "catalogo")
    db = cm.__enter__()
    if not _SEMBRADO:
        _sembrar(db)
        _SEMBRADO = True
    return cm, db


# ---- lectura ----
def _resolver(db, nombre: str) -> str | None:  # noqa: ANN001
    """Resuelve el nombre de una receta: exacto (sin distinguir mayúsculas) o parcial. Salida: nombre real o None."""
    n = (nombre or "").strip()
    if not n:
        return None
    r = db.execute("SELECT nombre FROM recetas WHERE lower(nombre)=lower(%s)", (n,)).fetchone()
    if r:
        return r["nombre"]
    r = db.execute("SELECT nombre FROM recetas WHERE lower(nombre) LIKE lower(%s) ORDER BY nombre LIMIT 1",
                   (f"%{n}%",)).fetchone()
    return r["nombre"] if r else None


def listar_ingredientes() -> list[dict]:
    cm, db = _asegurar()
    try:
        filas = db.execute("SELECT nombre, unidad, precio_clp, kcal, grupo, alergenos FROM ingredientes "
                           "ORDER BY nombre").fetchall()
        return [dict(f) for f in filas]
    finally:
        cm.__exit__(None, None, None)


def listar_recetas(cocina: str | None = None) -> list[dict]:
    cm, db = _asegurar()
    try:
        if cocina:
            filas = db.execute("SELECT nombre, cocina, tipo, sensible_calor, porciones_base, descripcion "
                               "FROM recetas WHERE cocina=%s ORDER BY nombre", (cocina,)).fetchall()
        else:
            filas = db.execute("SELECT nombre, cocina, tipo, sensible_calor, porciones_base, descripcion "
                               "FROM recetas ORDER BY cocina, nombre").fetchall()
        return [dict(f) for f in filas]
    finally:
        cm.__exit__(None, None, None)


def ver_receta(nombre: str) -> dict:
    cm, db = _asegurar()
    try:
        real = _resolver(db, nombre)
        if not real:
            return {"nota": f"No existe la receta «{nombre}»."}
        r = db.execute("SELECT * FROM recetas WHERE nombre=%s", (real,)).fetchone()
        items = db.execute("SELECT i.ingrediente, i.cantidad, g.unidad FROM receta_items i "
                           "JOIN ingredientes g ON g.nombre=i.ingrediente WHERE i.receta=%s", (real,)).fetchall()
        return {"nombre": r["nombre"], "cocina": r["cocina"], "tipo": r["tipo"],
                "porciones_base": r["porciones_base"], "descripcion": r["descripcion"],
                "ingredientes": [{"ingrediente": it["ingrediente"], "cantidad": it["cantidad"],
                                  "unidad": it["unidad"]} for it in items]}
    finally:
        cm.__exit__(None, None, None)


def alergenos_de(nombre: str) -> list[str]:
    cm, db = _asegurar()
    try:
        real = _resolver(db, nombre) or nombre
        filas = db.execute("SELECT g.alergenos FROM receta_items i JOIN ingredientes g "
                           "ON g.nombre=i.ingrediente WHERE i.receta=%s", (real,)).fetchall()
        out: set[str] = set()
        for f in filas:
            out |= {a for a in (f["alergenos"] or "").split(",") if a}
        return sorted(out)
    finally:
        cm.__exit__(None, None, None)


def costear_receta(nombre: str, personas: int = 4) -> dict:
    cm, db = _asegurar()
    try:
        real = _resolver(db, nombre)
        if not real:
            return {"nota": f"No existe la receta «{nombre}»."}
        r = db.execute("SELECT porciones_base FROM recetas WHERE nombre=%s", (real,)).fetchone()
        base = r["porciones_base"] or personas
        factor = personas / base
        filas = db.execute("SELECT i.ingrediente, i.cantidad, g.unidad, g.precio_clp FROM receta_items i "
                           "JOIN ingredientes g ON g.nombre=i.ingrediente WHERE i.receta=%s", (real,)).fetchall()
        detalle, total = [], 0.0
        for f in filas:
            cant = f["cantidad"] * factor
            costo = cant * f["precio_clp"]
            total += costo
            detalle.append({"ingrediente": f["ingrediente"], "cantidad": round(cant, 2),
                            "unidad": f["unidad"], "precio_unitario_clp": f["precio_clp"], "costo_clp": round(costo)})
        return {"receta": real, "personas": personas, "porciones_base": base, "detalle": detalle,
                "total_clp": round(total), "por_persona_clp": round(total / personas)}
    finally:
        cm.__exit__(None, None, None)


def resumen() -> dict:
    cm, db = _asegurar()
    try:
        ning = db.execute("SELECT COUNT(*) AS n FROM ingredientes").fetchone()["n"]
        por = {}
        for f in db.execute("SELECT cocina, COUNT(*) AS n FROM recetas GROUP BY cocina").fetchall():
            por[f["cocina"]] = f["n"]
        return {"ingredientes": ning, "recetas": sum(por.values()), "por_cocina": por,
                "backend": db.backend}
    finally:
        cm.__exit__(None, None, None)


# ---- escritura (CRUD, editable desde la app admin) ----
def upsert_ingrediente(nombre: str, unidad: str, precio_clp: float, kcal: float = 0,
                       grupo: str = "", alergenos: str = "") -> bool:
    if not (nombre and unidad):
        return False
    cm, db = _asegurar()
    try:
        db.execute("INSERT INTO ingredientes (nombre, unidad, precio_clp, kcal, grupo, alergenos) "
                   "VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT (nombre) DO UPDATE SET unidad=excluded.unidad, "
                   "precio_clp=excluded.precio_clp, kcal=excluded.kcal, grupo=excluded.grupo, "
                   "alergenos=excluded.alergenos",
                   (nombre, unidad, float(precio_clp or 0), float(kcal or 0), grupo, alergenos))
        return True
    finally:
        cm.__exit__(None, None, None)


def borrar_ingrediente(nombre: str) -> bool:
    cm, db = _asegurar()
    try:
        usos = db.execute("SELECT COUNT(*) AS n FROM receta_items WHERE ingrediente=%s", (nombre,)).fetchone()["n"]
        if usos:
            return False  # no borrar un ingrediente en uso
        cur = db.execute("DELETE FROM ingredientes WHERE nombre=%s", (nombre,))
        return cur.rowcount > 0
    finally:
        cm.__exit__(None, None, None)


def upsert_receta(nombre: str, cocina: str, tipo: str, porciones_base: int,
                  descripcion: str = "", sensible_calor: bool = False) -> bool:
    if not (nombre and cocina and tipo and porciones_base):
        return False
    cm, db = _asegurar()
    try:
        db.execute("INSERT INTO recetas (nombre, cocina, tipo, sensible_calor, porciones_base, descripcion) "
                   "VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT (nombre) DO UPDATE SET cocina=excluded.cocina, "
                   "tipo=excluded.tipo, sensible_calor=excluded.sensible_calor, "
                   "porciones_base=excluded.porciones_base, descripcion=excluded.descripcion",
                   (nombre, cocina, tipo, 1 if sensible_calor else 0, int(porciones_base), descripcion))
        return True
    finally:
        cm.__exit__(None, None, None)


def set_item(receta: str, ingrediente: str, cantidad: float) -> bool:
    """Agrega o actualiza un ítem (ingrediente+cantidad) de una receta."""
    cm, db = _asegurar()
    try:
        db.execute("INSERT INTO receta_items (receta, ingrediente, cantidad) VALUES (%s,%s,%s) "
                   "ON CONFLICT (receta, ingrediente) DO UPDATE SET cantidad=excluded.cantidad",
                   (receta, ingrediente, float(cantidad or 0)))
        return True
    finally:
        cm.__exit__(None, None, None)


def borrar_item(receta: str, ingrediente: str) -> bool:
    cm, db = _asegurar()
    try:
        cur = db.execute("DELETE FROM receta_items WHERE receta=%s AND ingrediente=%s", (receta, ingrediente))
        return cur.rowcount > 0
    finally:
        cm.__exit__(None, None, None)


def borrar_receta(nombre: str) -> bool:
    cm, db = _asegurar()
    try:
        db.execute("DELETE FROM receta_items WHERE receta=%s", (nombre,))
        cur = db.execute("DELETE FROM recetas WHERE nombre=%s", (nombre,))
        return cur.rowcount > 0
    finally:
        cm.__exit__(None, None, None)
