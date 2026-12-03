# --8<-- encabezado-grupo
# Archivo: src/agente_catering/herramientas.py
# Objetivo: Herramientas (@tool) del ciclo ReAct del agente principal: costeo, restricciones, clima (A2A/MCP), reglas, logística, RAG y GraphRAG.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261130
# Última modificación: 20261203
# --8<-- fin-encabezado-grupo
"""Herramientas del agente principal (PROPUESTA §3.3).

Devuelven **JSON en texto** (el modelo lo lee; `armar_cotizacion` lo vuelve a leer para la plantilla
determinista). Los errores se devuelven como texto, no se lanzan. Las que necesitan el evento o los
resultados previos los reciben por `InjectedState` (el modelo no copia números: L5/L6).
`confirmar_pedido` y el envío de correo **no** están aquí: viven en el flujo de pedido, detrás del
control de permisos (seguridad de la pauta).
"""
from __future__ import annotations

import json
from typing import Annotated

from langchain_core.messages import ToolMessage
from langchain_core.tools import tool
from langgraph.prebuilt import InjectedState

from src.agente_catering import reglas
from src.catalogo import bd_catalogo

# Claves en forma canónica (sin «sin»): `reglas.restriccion_canonica` normaliza lo que llegue, así
# que «sin gluten», «libre de gluten» y «gluten» caen todas acá.
_EXCLUYE = {"gluten": {"gluten"}, "mani": {"mani"},
            "mariscos": {"mariscos", "pescado"}, "marisco": {"mariscos", "pescado"}}
_DIETAS = {"vegetariano", "vegano"}
_GRUPOS_ANIMALES = {"carne", "pollo", "cerdo", "pescado", "marisco"}


def _js(d) -> str:
    return json.dumps(d, ensure_ascii=False)


def json_o_none(texto: str) -> dict | None:
    """Objetivo: decodificar la salida JSON de una herramienta. Salida: dict o None si no es JSON-objeto."""
    try:
        d = json.loads(texto)
        return d if isinstance(d, dict) else None
    except (TypeError, json.JSONDecodeError):
        return None


def ultimo_resultado(react: list, nombre: str) -> dict | None:
    """Objetivo: el último resultado JSON de la herramienta `nombre` en los mensajes del ciclo ReAct.
    Entrada: react (mensajes del turno), nombre. Salida: dict o None."""
    for m in reversed(react or []):
        if isinstance(m, ToolMessage) and m.name == nombre:
            return json_o_none(m.content)
    return None


def costear(platos: list[str], personas: int) -> dict:
    """Objetivo: costear un menú (función pura sobre el catálogo). Entrada: nombres de platos, personas.
    Salida: {lineas[], subtotal_por_cocina{}, total_menu, alergenos[], no_encontrados[]}."""
    lineas, no, por_cocina, alerg = [], [], {}, set()
    for p in platos:
        c = bd_catalogo.costear_receta(p, personas)
        if "nota" in c:
            no.append(p)
            continue
        r = bd_catalogo.ver_receta(c["receta"])
        a = bd_catalogo.alergenos_de(c["receta"])
        sens = next((x["sensible_calor"] for x in bd_catalogo.listar_recetas(r["cocina"])
                     if x["nombre"] == c["receta"]), 0)
        lineas.append({"receta": c["receta"], "cocina": r["cocina"], "tipo": r["tipo"], "personas": personas,
                       "costo_clp": c["total_clp"], "sensible_calor": bool(sens),
                       "crudo": bool(sens) and bool({"pescado", "mariscos"} & set(a)), "alergenos": a})
        por_cocina[r["cocina"]] = por_cocina.get(r["cocina"], 0) + c["total_clp"]
        alerg |= set(a)
    return {"lineas": lineas, "subtotal_por_cocina": por_cocina,
            "total_menu": sum(x["costo_clp"] for x in lineas), "alergenos": sorted(alerg), "no_encontrados": no}


def restricciones_no_reconocidas(restricciones: list[str]) -> list[str]:
    """Objetivo: las restricciones que este filtro NO sabe aplicar, para poder decirlo en vez de
    callarlo. Entradas: restricciones (list[str]). Salida: list[str] — las originales, sin repetir."""
    vistas, fuera = set(), []
    for r in restricciones or []:
        c = reglas.restriccion_canonica(r)
        if c and c not in _EXCLUYE and c not in _DIETAS and c not in vistas:
            vistas.add(c)
            fuera.append(r)
    return fuera


def platos_validos(restricciones: list[str], cocina: str | None = None) -> list[dict]:
    """Objetivo: platos del catálogo que cumplen TODAS las restricciones (vegano, vegetariano, gluten,
    mani, mariscos), derivado de los ingredientes.

    Las restricciones valen **con o sin «sin»**: antes se comparaba contra la clave literal
    «sin gluten», así que `["gluten","mani"]` no filtraba nada **y no avisaba** — devolvía los 40
    platos, *Pollo con maní* incluido. Lo que el filtro no sabe aplicar no se ignora: sale por
    `restricciones_no_reconocidas()` y la herramienta lo informa.

    Salida: [{nombre, cocina, tipo, alergenos}]."""
    grupos = {i["nombre"]: i["grupo"] for i in bd_catalogo.listar_ingredientes()}
    out = []
    for r in bd_catalogo.listar_recetas(cocina or None):
        a = set(bd_catalogo.alergenos_de(r["nombre"]))
        g = {grupos.get(i["ingrediente"]) for i in bd_catalogo.ver_receta(r["nombre"]).get("ingredientes", [])}
        ok = True
        for res in restricciones or []:
            res = reglas.restriccion_canonica(res)
            if res in _EXCLUYE and a & _EXCLUYE[res]:
                ok = False
            elif res == "vegetariano" and g & _GRUPOS_ANIMALES:
                ok = False
            elif res == "vegano" and g & (_GRUPOS_ANIMALES | {"lacteo", "huevo"}):
                ok = False
        if ok:
            out.append({"nombre": r["nombre"], "cocina": r["cocina"], "tipo": r["tipo"], "alergenos": sorted(a)})
    return out


@tool
def costear_menu(platos: list[str], personas: int) -> str:
    """Costea un menú del catálogo para N personas. Devuelve líneas (plato, cocina, costo) y subtotal por
    cocina. Usa SOLO nombres de platos del catálogo. Los montos salen de aquí, nunca los inventes."""
    r = costear(platos, personas)
    if not r["lineas"]:
        return f"{reglas.MARCA_LIMITE}: ningún plato está en el catálogo ({', '.join(r['no_encontrados'])}). " \
               "Ofrece alternativas del catálogo (chilena, peruana o china)."
    return _js(r)


@tool
def verificar_restricciones(restricciones: list[str], cocina: str | None = None) -> str:
    """Lista los platos del catálogo que cumplen restricciones alimentarias (vegano, vegetariano, sin gluten,
    sin mani, sin mariscos), opcionalmente de una cocina (chilena|peruana|china)."""
    fuera = restricciones_no_reconocidas(restricciones)
    salida = {"restricciones": restricciones, "cocina": cocina,
              "platos": platos_validos(restricciones, cocina)}
    if fuera:
        # Decirlo es la diferencia entre «no aplica» y «no sé aplicarla». Callarlo fue el defecto.
        salida["no_reconocidas"] = fuera
        salida["aviso"] = ("No sé filtrar por " + ", ".join(fuera)
                           + ": díselo al cliente, no supongas que los platos cumplen.")
    return _js(salida)


@tool
def consultar_clima_evento(comuna: str, fecha: str) -> str:
    """Pronóstico del día del evento (fecha AAAA-MM-DD). Chile: lo ENCARGA por A2A al agente meteorologia;
    Mendoza: MCP Meteosource. Si no hay pronóstico devuelve disponible=false: nunca inventes el clima.
    Úsala solo si el evento es al aire libre y faltan 7 días o menos."""
    from src.agente_catering.clima import consultar_clima  # noqa: PLC0415

    return _js(consultar_clima(comuna, fecha))


@tool
def aplicar_reglas_clima(state: Annotated[dict, InjectedState]) -> str:
    """Aplica las reglas climáticas C1–C8 al evento con el último clima y menú obtenidos. Devuelve las reglas
    gatilladas, ajustes y platos a QUITAR (p. ej. pescado crudo con calor extremo): si hay platos a quitar,
    vuelve a costear el menú con sustitutos."""
    react = state.get("react", [])
    clima = ultimo_resultado(react, "consultar_clima_evento")
    menu = (ultimo_resultado(react, "costear_menu") or {}).get("lineas", [])
    return _js(reglas.aplicar_reglas_clima(clima, state.get("evento", {}), menu))


@tool
def calcular_logistica(state: Annotated[dict, InjectedState]) -> str:
    """Calcula la logística (garzones, vajilla, traslado y los ítems climáticos: carpa, toldo, estufas,
    estación de frío) del evento según las reglas climáticas ya aplicadas."""
    ev = state.get("evento", {})
    rc = ultimo_resultado(state.get("react", []), "aplicar_reglas_clima") or {}
    return _js(reglas.calcular_logistica(int(ev.get("personas") or 0), bool(ev.get("aire_libre")),
                                         ev.get("horario"), rc.get("items", [])))


@tool
def buscar_documentos(pregunta: str) -> str:
    """Busca en los documentos del catering (política de clima, condiciones del contrato, anticipo y
    cancelación, manipulación de alimentos, fichas de recetas). Devuelve fragmentos con su FUENTE: cítala."""
    from src import rag  # noqa: PLC0415

    try:
        frags = rag.buscar(pregunta, k=3)
    except Exception as e:  # noqa: BLE001 - RAG caído: se dice, no se inventa
        return f"RAG no disponible ({type(e).__name__}): responde sin documentos y dilo."
    return _js({"fragmentos": frags})


@tool
def buscar_grafo(pregunta: str, restricciones: list[str] | None = None, cocinas: list[str] | None = None,
                 calor_extremo: bool = False, excluir_proveedor: str | None = None) -> str:
    """GraphRAG: recorre el grafo Cocina→Receta→Ingrediente→Alérgeno/Proveedor y Receta→SENSIBLE_A→Calor para
    preguntas que conectan datos (p. ej. 'un plato de cada cocina sin gluten ni maní, apto a 33 °C, sin
    comprar en el almacén asiático'). Devuelve candidatos, descartes con su RECORRIDO y la razón."""
    from src.agente_catering import grafo  # noqa: PLC0415

    return _js(grafo.consultar(restricciones or [], cocinas or [], calor_extremo, excluir_proveedor))


@tool
def listar_platos(cocina: str | None = None) -> str:
    """Lista los platos del catálogo (opcionalmente de una cocina: chilena|peruana|china) con su tipo."""
    return _js([{"nombre": r["nombre"], "cocina": r["cocina"], "tipo": r["tipo"]}
                for r in bd_catalogo.listar_recetas(cocina or None)])


HERRAMIENTAS_COTIZAR = [costear_menu, verificar_restricciones, consultar_clima_evento, aplicar_reglas_clima,
                        calcular_logistica, buscar_documentos]
HERRAMIENTAS_CONSULTAR = [listar_platos, verificar_restricciones, buscar_documentos, buscar_grafo]
CON_ESTADO = {"aplicar_reglas_clima", "calcular_logistica"}
