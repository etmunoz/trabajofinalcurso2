# --8<-- encabezado-grupo
# Archivo: src/agente_catering/grafo.py
# Objetivo: GraphRAG del catering: grafo Cocina–Receta–Ingrediente–Alérgeno/Proveedor/Calor en PostgreSQL+InMem y su recorrido.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261130
# Última modificación: 20261203
# --8<-- fin-encabezado-grupo
"""GraphRAG (ampliación +1,0, PROPUESTA §7.1; decisión D5: aislado, sin Neo4j compartido).

Modelo (aristas dirigidas en la tabla `grafo_aristas`):
  Receta –ES_DE→ Cocina · Receta –CONTIENE→ Ingrediente · Ingrediente –TIENE_ALERGENO→ Alérgeno
  Ingrediente –LO_PROVEE→ Proveedor · Ingrediente –ES_GRUPO→ Grupo · Receta –SENSIBLE_A→ Calor
Se **carga** desde el catálogo (`cargar()`, idempotente) y se **recorre** con `consultar()`, que devuelve
los candidatos y cada descarte con el **camino** de relaciones que lo justifica.
"""
from __future__ import annotations

import re

from src.catalogo import bd_catalogo
from src.config import almacen

DDL = ["CREATE TABLE IF NOT EXISTS grafo_aristas (origen TEXT NOT NULL, relacion TEXT NOT NULL, "
       "destino TEXT NOT NULL, PRIMARY KEY (origen, relacion, destino))"]
_FIRMA = "catering_grafo_v1"

ASIATICOS = {"salsa de soya", "sillao", "tamari", "salsa de ostras", "aceite de sésamo", "sésamo", "masa wantán",
             "fideos de huevo", "brotes de soya", "vinagre de arroz"}
_PROVEEDOR_GRUPO = {"pescado": "pescadería", "marisco": "pescadería", "carne": "carnicería", "pollo": "carnicería",
                    "cerdo": "carnicería", "vegetal": "feria", "fruta": "feria", "condimento": "feria"}
_EXCLUYE = {"gluten": {"gluten"}, "mani": {"mani"}, "mariscos": {"mariscos", "pescado"},
            "marisco": {"mariscos", "pescado"}}
_DIETAS = {"vegano", "vegetariano"}
_ANIMALES = {"carne", "pollo", "cerdo", "pescado", "marisco"}


def proveedor_de(ingrediente: str, grupo: str) -> str:
    """Objetivo: proveedor de un ingrediente (almacén asiático, pescadería, carnicería, feria o almacén)."""
    if ingrediente in ASIATICOS:
        return "almacén asiático"
    return _PROVEEDOR_GRUPO.get(grupo, "almacén")


def construir_aristas() -> list[tuple[str, str, str]]:
    """Objetivo: derivar las aristas del grafo desde el catálogo vigente. Salida: [(origen, relacion, destino)]."""
    aristas: set[tuple[str, str, str]] = set()
    for i in bd_catalogo.listar_ingredientes():
        n = i["nombre"]
        aristas.add((n, "LO_PROVEE", proveedor_de(n, i["grupo"])))
        aristas.add((n, "ES_GRUPO", i["grupo"]))
        for a in (i["alergenos"] or "").split(","):
            if a:
                aristas.add((n, "TIENE_ALERGENO", a))
    for r in bd_catalogo.listar_recetas():
        aristas.add((r["nombre"], "ES_DE", r["cocina"]))
        if r["sensible_calor"]:
            aristas.add((r["nombre"], "SENSIBLE_A", "calor"))
        for it in bd_catalogo.ver_receta(r["nombre"]).get("ingredientes", []):
            aristas.add((r["nombre"], "CONTIENE", it["ingrediente"]))
    return sorted(aristas)


def cargar() -> int:
    """Objetivo: (re)cargar el grafo en la tabla `grafo_aristas` (solo esa tabla, propia). Salida: nº de aristas."""
    aristas = construir_aristas()
    with almacen.conn(DDL, _FIRMA) as db:
        db.execute("DELETE FROM grafo_aristas")
        for a in aristas:
            db.execute("INSERT INTO grafo_aristas (origen, relacion, destino) VALUES (%s,%s,%s)", a)
    return len(aristas)


def _adyacencia() -> dict[str, dict[str, set[str]]]:
    """Objetivo: leer el grafo (cargándolo si está vacío) como {origen: {relacion: {destinos}}}."""
    with almacen.conn(DDL, _FIRMA) as db:
        filas = db.execute("SELECT origen, relacion, destino FROM grafo_aristas").fetchall()
    if not filas:
        cargar()
        with almacen.conn(DDL, _FIRMA) as db:
            filas = db.execute("SELECT origen, relacion, destino FROM grafo_aristas").fetchall()
    g: dict[str, dict[str, set[str]]] = {}
    for f in filas:
        g.setdefault(f["origen"], {}).setdefault(f["relacion"], set()).add(f["destino"])
    return g


def consultar(restricciones: list[str], cocinas: list[str], calor_extremo: bool = False,
              excluir_proveedor: str | None = None) -> dict:
    """Objetivo: recorrer el grafo para armar un menú que cumpla restricciones conectadas.
    Entrada: restricciones (sin gluten, sin mani, sin mariscos, vegano, vegetariano), cocinas (vacío = las 3),
    calor_extremo (descarta Receta–SENSIBLE_A→calor), excluir_proveedor (p. ej. 'almacén asiático').
    Las restricciones valen con o sin «sin» («gluten» = «sin gluten»): antes, sin el prefijo, el filtro
    de alérgenos no se aplicaba y no avisaba. Lo que no se reconoce vuelve en `no_reconocidas`.
    Salida: {por_cocina{cocina: {candidatos[], descartes[{receta, razon, recorrido}]}}, propuesta[],
    no_reconocidas[]}."""
    from src.agente_catering.reglas import normalizar  # noqa: PLC0415

    g = _adyacencia()
    res = [re.sub(r"^(sin|libre de|no)\s+", "", normalizar(r)).strip() for r in restricciones]
    prohibidos = set().union(*(_EXCLUYE.get(r, set()) for r in res)) if res else set()
    excl = normalizar(excluir_proveedor or "")
    cocinas = [normalizar(c) for c in cocinas] or ["chilena", "peruana", "china"]
    out: dict = {"por_cocina": {}, "propuesta": [],
                 "no_reconocidas": [r for r in res if r not in _EXCLUYE and r not in _DIETAS]}
    for cocina in cocinas:
        cand, desc = [], []
        for receta in sorted(o for o, rel in g.items() if cocina in rel.get("ES_DE", set())):
            camino = None
            if calor_extremo and "calor" in g[receta].get("SENSIBLE_A", set()):
                camino = (f"{receta} –SENSIBLE_A→ calor", "sensible al calor (no apto al aire libre con calor extremo)")
            for ing in sorted(g[receta].get("CONTIENE", set())):
                if camino:
                    break
                nodo = g.get(ing, {})
                for a in sorted(nodo.get("TIENE_ALERGENO", set()) & prohibidos):
                    camino = (f"{receta} –CONTIENE→ {ing} –TIENE_ALERGENO→ {a}", f"contiene {a}")
                    break
                grupos = nodo.get("ES_GRUPO", set())
                if not camino and "vegetariano" in res and grupos & _ANIMALES:
                    camino = (f"{receta} –CONTIENE→ {ing} –ES_GRUPO→ {next(iter(grupos))}", "no vegetariano")
                if not camino and "vegano" in res and grupos & (_ANIMALES | {"lacteo", "huevo"}):
                    camino = (f"{receta} –CONTIENE→ {ing} –ES_GRUPO→ {next(iter(grupos))}", "no vegano")
                prov = next(iter(nodo.get("LO_PROVEE", set())), "")
                if not camino and excl and normalizar(prov) == excl:
                    camino = (f"{receta} –CONTIENE→ {ing} –LO_PROVEE→ {prov}", f"se compra en {prov}")
            if camino:
                desc.append({"receta": receta, "razon": camino[1], "recorrido": camino[0]})
            else:
                cand.append({"receta": receta, "recorrido": f"{cocina} ←ES_DE– {receta} (todos sus ingredientes pasan)"})
        out["por_cocina"][cocina] = {"candidatos": cand, "descartes": desc}
        if cand:
            out["propuesta"].append({"cocina": cocina, "receta": cand[0]["receta"]})
    return out


def aviso_restricciones(resultado: dict) -> str:
    """Objetivo: el aviso de lo que el grafo NO supo filtrar, para ponerlo **antes** de la respuesta.

    Va arriba a propósito. El recorrido lo lleva al final —ahí sustenta lo ya dicho— pero una
    advertencia de alérgenos al pie no cumple su función: Fabio Durán vio que el texto del modelo
    listaba Ají de gallina como «sin lactosa» mientras el aviso, doce líneas más abajo, decía que la
    lactosa no se había filtrado. Quien lee de arriba hacia abajo ya decidió antes de llegar.

    Entrada: salida de `consultar`. Salida: str — el aviso, o vacío si no hay nada que advertir.
    """
    fuera = resultado.get("no_reconocidas") or []
    if not fuera:
        return ""
    return (f"⚠ OJO: no sé filtrar por {', '.join(fuera)}. La lista de abajo **no** lo tiene en "
            f"cuenta, así que puede incluir platos que no cumplan. Verifícalo antes de ofrecerlos "
            f"a alguien con esa restricción.")


def recorrido_texto(resultado: dict, max_descartes: int = 8) -> str:
    """Objetivo: el recorrido que sustenta la respuesta, en texto, para mostrarlo junto a ella (la pauta
    pide «recorrido de relaciones y respuesta respaldada»; el LLM tiende a resumirlo y perderlo).
    Entrada: salida de `consultar`. Salida: bloque de texto; vacío si no hay nada que mostrar."""
    lineas = []
    for c, d in (resultado.get("por_cocina") or {}).items():
        elegido = next((p["receta"] for p in resultado.get("propuesta", []) if p["cocina"] == c), None)
        cand = next((x for x in d.get("candidatos", []) if x["receta"] == elegido), None)
        lineas.append(f"  ✓ {cand['recorrido']}" if cand else f"  ✗ {c}: ningún plato cumple todas las condiciones")
        lineas += [f"    – {x['recorrido']}" for x in d.get("descartes", [])[:max_descartes]]
        if len(d.get("descartes", [])) > max_descartes:
            lineas.append(f"    – … y {len(d['descartes']) - max_descartes} descartes más")
    if resultado.get("no_reconocidas"):
        lineas.append(f"  ⚠ restricciones no reconocidas por el grafo: {', '.join(resultado['no_reconocidas'])}")
    return ("Recorrido en el grafo:\n" + "\n".join(lineas)) if lineas else ""
