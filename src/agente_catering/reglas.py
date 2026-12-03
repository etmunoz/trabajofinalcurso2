# --8<-- encabezado-grupo
# Archivo: src/agente_catering/reglas.py
# Objetivo: Reglas DETERMINISTAS del catering: límites L1–L3/L7/L8, reglas climáticas C1–C8, logística y router por palabras clave.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261130
# Última modificación: 20261203
# --8<-- fin-encabezado-grupo
"""Reglas puras del agente principal (PROPUESTA §1.4 y §4).

Todo aquí es determinista y sin red: las mismas entradas dan los mismos resultados, y cada ajuste cita
la regla que lo generó. El LLM **no decide** una regla ni un monto: solo llama a estas funciones (vía
herramientas) y redacta. Así las reglas se prueban offline (`tests/test_catering_reglas.py`).
"""
from __future__ import annotations

import os
import re
import unicodedata
from datetime import date, timedelta

# ── Límites del negocio (configurables por entorno; ver .env.example) ──
PERSONAS_MIN, PERSONAS_MAX = 10, 300                                   # L1
DIAS_PRONOSTICO = 7                                                    # L2 / C7
DESCUENTO_MAX_VENDEDOR = float(os.environ.get("DESCUENTO_MAX_VENDEDOR", "10"))  # L7
DESCUENTO_MAX = 20.0                                                   # L7 (tope absoluto)
MONTO_APROBACION = int(os.environ.get("MONTO_APROBACION", "1500000"))  # L8

# ── L3 · Área de servicio: comuna → ciudad de referencia del agente meteorologia ──
_SANTIAGO = ["santiago", "pirque", "colina", "cajon del maipo", "san jose de maipo", "providencia",
             "las condes", "vitacura", "lo barnechea", "nunoa", "la reina", "maipu", "puente alto",
             "la florida", "penalolen", "buin", "paine", "talagante", "penaflor", "lampa", "chicureo",
             "calera de tango", "san bernardo", "melipilla", "recoleta", "independencia", "macul"]
_VALPARAISO = ["valparaiso", "vina del mar", "casablanca", "zapallar", "concon", "quilpue",
               "villa alemana", "quintero", "algarrobo", "el quisco", "papudo", "limache", "olmue"]
_RANCAGUA = ["rancagua", "machali", "pichidegua", "graneros", "donihue", "requinoa", "rengo",
             "san fernando", "santa cruz", "pichilemu", "codegua"]
COMUNA_A_CIUDAD: dict[str, tuple[str, str]] = {
    **{c: ("santiago", "CL") for c in _SANTIAGO},
    **{c: ("valparaiso", "CL") for c in _VALPARAISO},
    **{c: ("rancagua", "CL") for c in _RANCAGUA},
    "mendoza": ("mendoza", "AR"),  # servicio internacional especial: clima vía MCP
}

# ── Costos logísticos referenciales (CLP) ──
COSTO = {"garzon": 45000, "vajilla_pp": 1500, "traslado": 60000, "carpa_pp": 6000,
         "carpa_estructural_pp": 9000, "estufa": 25000, "toldo_pp": 2500, "estacion_frio": 80000}

MARCA_LIMITE = "FUERA_DE_LIMITE"  # prefijo que gatilla la parada P4 del ciclo ReAct


def normalizar(texto: str) -> str:
    """Objetivo: minúsculas sin tildes ni espacios extra. Entrada: texto. Salida: str normalizado."""
    t = unicodedata.normalize("NFKD", (texto or "").strip().lower())
    return " ".join("".join(c for c in t if not unicodedata.combining(c)).split())


# «sin gluten», «libre de gluten», «no gluten» y «gluten» son la misma restricción dicha de cuatro
# formas. Quien escribe el pedido las usa indistintamente, y el modelo que extrae los datos también.
_PREFIJO_RESTRICCION = re.compile(r"^(?:sin|libre de|no)\s+")


def restriccion_canonica(restriccion: str) -> str:
    """Objetivo: dejar una restricción en su forma comparable, sin el prefijo de negación.

    Existe porque el filtro de alérgenos comparaba contra claves literales («sin gluten»), así que
    una restricción escrita de otra forma **no filtraba nada y no avisaba**: con `["gluten","mani"]`
    se proponía *Pollo con maní*. Es la misma regla en los dos filtros —el del catálogo y el del
    grafo— y vive acá para que no vuelvan a divergir.

    Entradas: restriccion (str). Salida: str — minúsculas, sin tildes y sin «sin/libre de/no».
    """
    return _PREFIJO_RESTRICCION.sub("", normalizar(restriccion)).strip()


def ciudad_de(comuna: str) -> tuple[str, str] | None:
    """Objetivo: resolver una comuna a (ciudad_referencia, país). Entrada: comuna (str).
    Salida: tupla o None si está fuera del área de servicio (L3)."""
    n = normalizar(comuna)
    if n in COMUNA_A_CIUDAD:
        return COMUNA_A_CIUDAD[n]
    for k, v in COMUNA_A_CIUDAD.items():  # tolera "Pirque, RM" o "en el Cajón del Maipo"
        if re.search(rf"\b{re.escape(k)}\b", n):
            return v
    return None


def validar_limites(evento: dict, hoy: date | None = None) -> dict:
    """Objetivo: aplicar L1 (personas), L2 (fecha) y L3 (área) a un evento.
    Entrada: evento {fecha 'AAAA-MM-DD', comuna, personas}; hoy (date, inyectable en tests). Solo valida
    los datos presentes (los faltantes se piden aparte).
    Salida: {ok, motivos[], ciudad_ref, pais, dias_hasta, con_pronostico, recotizar_desde}."""
    hoy = hoy or date.today()
    motivos: list[str] = []
    personas = evento.get("personas")
    if personas is not None and not (PERSONAS_MIN <= int(personas) <= PERSONAS_MAX):
        motivos.append(f"L1: no cotizamos eventos de {personas} personas; el rango es "
                       f"{PERSONAS_MIN}–{PERSONAS_MAX}.")
    dias_hasta, f = None, None
    if evento.get("fecha"):  # un dato ausente no es un límite violado: lo pide `pedir_dato`
        try:
            f = date.fromisoformat(str(evento["fecha"]))
            dias_hasta = (f - hoy).days
            if dias_hasta < 1:
                motivos.append("L2: la fecha debe ser al menos 1 día después de hoy.")
        except ValueError:
            motivos.append("L2: la fecha no es válida (usa AAAA-MM-DD).")
    destino = ciudad_de(evento.get("comuna") or "")
    if evento.get("comuna") and not destino:
        motivos.append(f"L3: «{evento.get('comuna')}» está fuera del área de servicio (RM, Valparaíso, "
                       "O'Higgins y Mendoza).")
    con_pron = dias_hasta is not None and 1 <= dias_hasta <= DIAS_PRONOSTICO
    recotizar = (f - timedelta(days=DIAS_PRONOSTICO)).isoformat() if f and not con_pron and not motivos else None
    return {"ok": not motivos, "motivos": motivos, "ciudad_ref": destino[0] if destino else None,
            "pais": destino[1] if destino else None, "dias_hasta": dias_hasta,
            "con_pronostico": con_pron, "recotizar_desde": recotizar}


def aplicar_reglas_clima(clima: dict | None, evento: dict, menu: list[dict]) -> dict:
    """Objetivo: reglas climáticas C1–C8 (PROPUESTA §4). Solo aplican al aire libre.
    Entrada: clima {disponible, max_c, min_c, precip_mm, prob_lluvia, viento_kmh, condicion};
    evento {aire_libre, horario}; menu [{receta, sensible_calor, crudo}].
    Salida: {reglas[], ajustes[{regla, texto}], items[{item, regla, obligatorio}], quitar[], resumen}."""
    out = {"reglas": [], "ajustes": [], "items": [], "quitar": [], "resumen": ""}
    if not evento.get("aire_libre"):
        out["resumen"] = "Condición climática: no aplica (evento bajo techo)."
        return out

    def agrega(regla, texto, item=None, obligatorio=True):
        if regla not in out["reglas"]:
            out["reglas"].append(regla)
        out["ajustes"].append({"regla": regla, "texto": texto})
        if item:
            out["items"].append({"item": item, "regla": regla, "obligatorio": obligatorio})

    if not clima or not clima.get("disponible"):
        agrega("C7", "Pronóstico no disponible: carpa y estufas quedan como líneas OPCIONALES; recotizar clima.",
               "carpa", obligatorio=False)
        out["items"].append({"item": "estufas", "regla": "C7", "obligatorio": False})
        out["resumen"] = "Condición climática: no disponible (no se inventa)."
        return out

    mm = clima.get("precip_mm") or 0
    prob = clima.get("prob_lluvia") or 0
    cond = normalizar(clima.get("condicion") or "")
    mx, mn = clima.get("max_c"), clima.get("min_c")
    viento = clima.get("viento_kmh")
    lluvia_txt = any(p in cond for p in ("lluvia", "chubasco", "tormenta", "llovizna"))
    if mm >= 5 or prob >= 60 or (lluvia_txt and mm >= 1):
        agrega("C1", f"Lluvia ({mm} mm, {prob} %): carpa OBLIGATORIA y menú caliente sugerido "
               "(cazuela, ají de gallina, sopa wantán).", "carpa", obligatorio=True)
    elif mm >= 1 or prob >= 30:
        agrega("C2", f"Posible lluvia ({mm} mm, {prob} %): carpa RECOMENDADA (opcional).",
               "carpa", obligatorio=False)
    if mx is not None and mx >= 30:
        agrega("C3", f"Calor ({mx} °C): toldo, bebestibles ×1,5 y platos sensibles al calor solo con "
               "estación refrigerada.", "toldo")
        if any(p.get("sensible_calor") for p in menu):
            out["items"].append({"item": "estacion_frio", "regla": "C3", "obligatorio": True})
    if mx is not None and mx >= 33:
        crudos = [p["receta"] for p in menu if p.get("crudo")]
        out["quitar"] = crudos
        agrega("C4", f"Calor extremo ({mx} °C): no se sirve pescado crudo al aire libre"
               + (f"; se quita: {', '.join(crudos)} (sustitutos: Chapsui de verduras, Ensalada chilena)."
                  if crudos else "."))
    if mn is not None and mn <= 8 and evento.get("horario") == "noche":
        agrega("C5", f"Frío de noche (mín {mn} °C): estufas exteriores (1 cada 20 personas), menú y bebida "
               "calientes.", "estufas")
    if viento is not None and viento >= 40:
        agrega("C6", f"Viento ({viento} km/h): carpa estructural (no liviana); sin velas ni manteles sueltos.",
               "carpa_estructural")
    if not out["reglas"]:
        agrega("C8", f"Clima favorable: {clima.get('condicion', '')}, {mn}–{mx} °C, {mm} mm.")
    out["resumen"] = " ".join(f"[{a['regla']}] {a['texto']}" for a in out["ajustes"])
    return out


def calcular_logistica(personas: int, aire_libre: bool, horario: str | None, items_clima: list[dict]) -> list[dict]:
    """Objetivo: líneas de logística con costo (PROPUESTA §3.3). Entrada: personas, aire_libre, horario,
    items_clima (de aplicar_reglas_clima). Salida: [{item, cantidad, costo_clp, obligatorio, regla}].
    Las líneas opcionales NO suman al total (las suma `total_cotizacion` solo si obligatorio)."""
    garzones = -(-personas // 15)
    lineas = [{"item": "garzones", "cantidad": garzones, "costo_clp": garzones * COSTO["garzon"],
               "obligatorio": True, "regla": "base"},
              {"item": "vajilla", "cantidad": personas, "costo_clp": personas * COSTO["vajilla_pp"],
               "obligatorio": True, "regla": "base"},
              {"item": "traslado", "cantidad": 1, "costo_clp": COSTO["traslado"], "obligatorio": True,
               "regla": "base"}]
    vistos = set()
    for it in items_clima:
        nombre = it["item"]
        if nombre in vistos:
            continue
        vistos.add(nombre)
        if nombre == "carpa" and any(i["item"] == "carpa_estructural" for i in items_clima):
            continue  # C6 reemplaza la carpa liviana
        if nombre == "estufas":
            cant = -(-personas // 20)
            costo = cant * COSTO["estufa"]
        elif nombre == "estacion_frio":
            cant, costo = 1, COSTO["estacion_frio"]
        else:  # carpa, carpa_estructural, toldo: por persona
            cant, costo = personas, personas * COSTO[f"{nombre}_pp"]
        lineas.append({"item": nombre, "cantidad": cant, "costo_clp": costo,
                       "obligatorio": bool(it.get("obligatorio", True)), "regla": it["regla"]})
    return lineas


def controlar_pedido(rol: str, descuento: float, total: int) -> tuple[str, str]:
    """Objetivo: control de permisos L7/L8 ANTES de escribir un pedido (fuera del ciclo ReAct).
    Entrada: rol ('vendedor'|'supervisor'), descuento (%), total (CLP sin descuento).
    Salida: (decision, motivo) con decision ∈ {'bloqueado', 'requiere_aprobacion', 'permitido'}."""
    if descuento < 0 or descuento > DESCUENTO_MAX:
        return "bloqueado", f"L7: el descuento máximo es {DESCUENTO_MAX:g} %."
    if rol == "supervisor":
        return "permitido", "supervisor"
    if descuento > DESCUENTO_MAX_VENDEDOR:
        return "requiere_aprobacion", f"L7: descuento {descuento:g} % > {DESCUENTO_MAX_VENDEDOR:g} % del vendedor"
    if total > MONTO_APROBACION:
        return "requiere_aprobacion", f"L8: total ${total:,} sobre ${MONTO_APROBACION:,}".replace(",", ".")
    return "permitido", "dentro del límite del vendedor"


_FUERA = r"\b(sushi|japones\w*|pizza\w*|hamburguesa\w*|tarjeta|pago|pagar|transferencia|reserva\w* (de |un )?local\w*)\b"


def fuera_explicito(texto: str) -> bool:
    """Objetivo: True si el texto pide algo explícitamente fuera del catálogo o del servicio (L4, L10).
    Tiene prioridad sobre el LLM: el router nunca manda «cotiza sushi» a cotizar."""
    return bool(re.search(_FUERA, normalizar(texto)))


# ── Router de respaldo por palabras clave (si el LLM falla o no hay cuota) ──
_PALABRAS = [
    ("fuera_alcance", _FUERA),
    ("confirmar", r"\b(confirm\w*|cierra\w*|aprueb\w*|descuento|envi\w+ (la )?cotizacion|enviala|mandala)\b"),
    ("modificar", r"\b(modific\w*|cambia\w*|agrega\w*|quita\w*|actualiza\w*)\b.*\bcotizacion\b|\ben la cotizacion\b"),
    ("consultar", r"(^|¿)(que|cuales|cuanto|cuantos)\b|\barma(me)? un menu\b|^si "),  # preguntas, antes que cotizar
    ("cotizar", r"\b(cotiz\w*|presupuesto|matrimonio|cumpleanos|evento|cena|almuerzo|coctel)\b"),
    ("consultar", r"\b(que platos|platos|menu|alergen\w*|sin gluten|vegan\w*|vegetarian\w*|receta|anticipo|"
                  r"cancel\w*|politica|condiciones|cuanto cuesta|ingrediente\w*|proveedor\w*|mani)\b"),
]


def clasificar_por_palabras(texto: str) -> str:
    """Objetivo: router de respaldo (PROPUESTA §3.1 [2]). Entrada: texto del usuario.
    Salida: intención ∈ {cotizar, modificar, consultar, confirmar, fuera_alcance}."""
    t = normalizar(texto)
    for intencion, patron in _PALABRAS:
        if re.search(patron, t):
            return intencion
    return "fuera_alcance"
