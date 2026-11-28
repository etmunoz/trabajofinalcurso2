# --8<-- encabezado-grupo
# Archivo: src/agente_cocinachilena/bd_recetas.py
# Objetivo: Recetas chilenas + costeo del agente, delegando al catálogo único en PostgreSQL+InMem (sin SQLite).
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261110 2013
# Última modificación: 20261128
# --8<-- fin-encabezado-grupo

"""Recetas chilenas + costeo del agente `cocinachilena`.

**Sin SQLite:** delega en el **catálogo único** `src/catalogo/bd_catalogo.py` (PostgreSQL primario +
InMem fallback), filtrando a la cocina **chilena**. Así el agente refleja lo que se edite en la app de
administración, y la persistencia es la misma del resto del sistema.

Costeo = `cantidad × precio_unitario` escalado por `personas / porciones_base`. Restricciones y kcal se
derivan de los ingredientes del catálogo (grupo/alérgenos/kcal). Estimaciones, no asesoría médica.
"""
from __future__ import annotations

from src.catalogo import bd_catalogo as _cat

COCINA = "chilena"
_GRUPOS_CARNE = {"carne", "pollo", "cerdo", "pescado", "marisco"}
_GRUPOS_ANIMAL = _GRUPOS_CARNE | {"lacteo", "huevo"}


def _ings_detalle() -> dict:
    """{nombre -> {unidad, precio_clp, kcal, grupo, alergenos}} de todos los ingredientes del catálogo."""
    return {i["nombre"]: i for i in _cat.listar_ingredientes()}


def asegurar_bd(forzar: bool = False):
    """Objetivo: garantizar que el catálogo esté disponible/sembrado. Salida: None."""
    _cat.resumen()  # fuerza la siembra si está vacío
    return None


def listar_recetas() -> list[dict]:
    """Objetivo: listar las recetas chilenas (nombre, porciones base y descripción)."""
    return [{"nombre": r["nombre"], "porciones_base": r["porciones_base"], "descripcion": r["descripcion"]}
            for r in _cat.listar_recetas(COCINA)]


def ver_receta(nombre: str) -> dict:
    """Objetivo: una receta con sus ingredientes (cantidad y unidad)."""
    r = _cat.ver_receta(nombre)
    if "nota" in r:
        return {"nota": f"No tengo la receta «{nombre}»."}
    return {"nombre": r["nombre"], "porciones_base": r["porciones_base"], "descripcion": r["descripcion"],
            "ingredientes": r["ingredientes"]}


def costear_receta(nombre: str, personas: int = 4) -> dict:
    """Costo de producir una receta para `personas`: por ingrediente, total y por persona (CLP)."""
    r = _cat.costear_receta(nombre, personas)
    if "nota" in r:
        return {"nota": f"No tengo la receta «{nombre}». Usa listar_recetas para ver las disponibles."}
    return r


def clasificar(nombre: str) -> dict:
    """Objetivo: marcar si una receta es vegetariana, vegana y/o sin gluten (según sus ingredientes)."""
    r = _cat.ver_receta(nombre)
    if "nota" in r:
        return {"nota": f"No tengo la receta «{nombre}»."}
    det = _ings_detalle()
    grupos = {det.get(it["ingrediente"], {}).get("grupo") for it in r["ingredientes"]}
    alerg = set(_cat.alergenos_de(nombre))
    return {"receta": nombre, "vegetariano": not (grupos & _GRUPOS_CARNE),
            "vegano": not (grupos & _GRUPOS_ANIMAL), "sin_gluten": "gluten" not in alerg}


def info_nutricional(nombre: str, personas: int = 4) -> dict:
    """Objetivo: estimación nutricional APROXIMADA (kcal) de una receta para `personas`."""
    r = _cat.ver_receta(nombre)
    if "nota" in r:
        return {"nota": f"No tengo la receta «{nombre}». Usa listar_recetas para ver las disponibles."}
    det = _ings_detalle()
    base = r["porciones_base"] or personas
    factor = personas / base
    total = sum(det.get(it["ingrediente"], {}).get("kcal", 0) * it["cantidad"] * factor
                for it in r["ingredientes"])
    return {"receta": nombre, "personas": personas, "kcal_total_aprox": round(total),
            "kcal_por_persona_aprox": round(total / personas),
            "nota": "Estimación aproximada a partir de valores tipo; no es asesoría nutricional."}


def recetas_por_restriccion(restriccion: str, personas: int = 4, umbral_clp: int = 1500) -> dict:
    """Objetivo: recetas chilenas que cumplen una restricción: 'vegetariano', 'vegano', 'sin gluten' o
    'economica' (costo por persona <= umbral_clp). Salida: {restriccion, recetas:[...]} o {nota}."""
    r = restriccion.lower().strip()
    es_veg = "vegetarian" in r
    es_vegano = "vegan" in r
    es_sg = "gluten" in r
    es_eco = any(k in r for k in ("econom", "barat", "presupuesto"))
    if not (es_veg or es_vegano or es_sg or es_eco):
        return {"nota": "Restricciones que manejo: vegetariano, vegano, sin gluten, económica."}
    salida = []
    for rec in _cat.listar_recetas(COCINA):
        nombre = rec["nombre"]
        c = clasificar(nombre)
        if es_vegano and not c["vegano"]:
            continue
        if es_veg and not c["vegetariano"]:
            continue
        if es_sg and not c["sin_gluten"]:
            continue
        por_persona = costear_receta(nombre, personas)["por_persona_clp"]
        if es_eco and por_persona > umbral_clp:
            continue
        salida.append({"receta": nombre, "por_persona_clp": por_persona})
    salida.sort(key=lambda x: x["por_persona_clp"])
    if not salida:
        return {"restriccion": restriccion, "recetas": [], "nota": "No encontré recetas que cumplan eso."}
    return {"restriccion": restriccion, "recetas": salida}
