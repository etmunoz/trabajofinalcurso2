# --8<-- encabezado-grupo
# Archivo: src/agente_catering/extraccion.py
# Objetivo: Extracción DETERMINISTA (regex) de los datos de un evento y de un pedido desde el texto del usuario.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261130
# Última modificación: 20261202
# --8<-- fin-encabezado-grupo
"""Extracción por reglas (sin LLM) de fecha, comuna, personas, aire libre, horario, platos y
restricciones; y de id de cotización, descuento y correo para confirmar.

Es la vía **de respaldo** (y el relleno de huecos) de `extraer_datos`: si el LLM falla o no hay cuota,
el flujo sigue con lo que se lee aquí. Nunca inventa: lo que no aparece queda en `None`.
"""
from __future__ import annotations

import re
from datetime import date, timedelta

from src.agente_catering.reglas import COMUNA_A_CIUDAD, normalizar

_MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
          "noviembre", "diciembre"]
_DIAS = {"lunes": 0, "martes": 1, "miercoles": 2, "jueves": 3, "viernes": 4, "sabado": 5, "domingo": 6}
_RESTRICCIONES = {"vegano": r"vegan", "vegetariano": r"vegetarian", "sin gluten": r"sin gluten|celiac",
                  "sin mani": r"sin mani", "sin mariscos": r"sin mariscos|sin pescado"}
_COCINAS = {"chilena": r"chilen", "peruana": r"peruan", "china": r"\bchin[ao]s?\b|chifa"}
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")


def _fecha(t: str, hoy: date) -> str | None:
    """Objetivo: leer una fecha (ISO, dd/mm[/aaaa], «12 de diciembre [de aaaa]», 'mañana', día de semana). Salida: 'AAAA-MM-DD' o None."""
    if m := re.search(r"\b(\d{4})-(\d{2})-(\d{2})\b", t):
        return m.group(0)
    if m := re.search(r"\b(\d{1,2})[/-](\d{1,2})(?:[/-](\d{2,4}))?\b", t):
        d, mo, a = int(m.group(1)), int(m.group(2)), m.group(3)
        anio = (int(a) + 2000 if a and len(a) == 2 else int(a)) if a else hoy.year
        try:
            f = date(anio, mo, d)
        except ValueError:
            return None
        if not a and f < hoy:
            f = date(anio + 1, mo, d)
        return f.isoformat()
    if m := re.search(rf"\b(\d{{1,2}}) de ({'|'.join(_MESES)})(?: (?:de|del) (\d{{4}}))?\b", t):
        d, mo, a = int(m.group(1)), _MESES.index(m.group(2)) + 1, m.group(3)
        try:
            f = date(int(a) if a else hoy.year, mo, d)
        except ValueError:
            return None
        return (date(f.year + 1, mo, d) if not a and f < hoy else f).isoformat()
    if re.search(r"\bpasado manana\b", t):
        return (hoy + timedelta(days=2)).isoformat()
    if re.search(r"\bmanana\b", t):
        return (hoy + timedelta(days=1)).isoformat()
    for nombre, wd in _DIAS.items():
        if re.search(rf"\b{nombre}\b", t):
            delta = (wd - hoy.weekday()) % 7 or 7
            return (hoy + timedelta(days=delta)).isoformat()
    return None


_NO_LUGAR = {"el", "la", "los", "las", "un", "una", "mi", "su", "tu", "nuestro", "nuestra", "casa", "jardin",
             "terraza", "salon", "patio", "parque", "playa", "oficina", "restaurante", "interior", "exterior",
             "cocina", "menu", "total", "pesos", "enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
             "agosto", "septiembre", "octubre", "noviembre", "diciembre", "lugar", "evento", "honor"}
_TRAS_LUGAR = r"(?=[,.;]|\s+(?:el|para|al|con|de|del|y|a las|por|cocina|menu)\b|\s*$)"
# La segunda palabra de un lugar nunca es un conector. Sin esta condición, «en la comuna de pirque
# **y** al aire libre» se leía como el lugar «pirque y»: la captura de dos palabras se comía la
# conjunción y la comuna quedaba escrita así en la cotización. Se vio en una grabación del canal de
# voz (evidencias/0039-canal-de-voz), donde dictar sin coma es lo normal: nadie dicta puntuación.
_NO_CONECTOR = r"(?!(?:y|e|o|u|al|a|para|con|por)\b)"


def _lugar_desconocido(t: str) -> str | None:
    """Objetivo: el lugar tras «en …» cuando no es una comuna conocida (Tokio, Narnia). Salida: str o None."""
    for m in re.finditer(
            rf"\ben (?:la comuna de |la ciudad de )?([a-z]+(?: {_NO_CONECTOR}[a-z]+)?){_TRAS_LUGAR}", t):
        if m.group(1).split()[0] not in _NO_LUGAR:
            return m.group(1)
    return None


def extraer_evento(texto: str, platos_catalogo: list[str], hoy: date | None = None) -> dict:
    """Objetivo: datos del evento desde el texto. Entrada: texto, nombres del catálogo, hoy.
    Salida: {fecha, comuna, personas, aire_libre, horario, platos[], cocinas[], restricciones[],
    delta_personas, id_cotizacion} — None/[] cuando el dato no aparece."""
    hoy = hoy or date.today()
    t = normalizar(texto)
    ev: dict = {"fecha": _fecha(t, hoy), "comuna": None, "personas": None, "aire_libre": None,
                "horario": None, "platos": [], "cocinas": [], "restricciones": [],
                "delta_personas": None, "id_cotizacion": None}
    if m := re.search(r"\bagreg\w*\s+(\d+)\s+personas", t):
        ev["delta_personas"] = int(m.group(1))
    elif m := re.search(r"(-?)\b(\d+(?:\.\d{3})*)\s+(personas|invitados|pax|asistentes)", t):
        ev["personas"] = int(m.group(1) + m.group(2).replace(".", ""))  # tal cual (−5, 100.000): lo juzga L1
    if m := re.search(r"cotizacion\s*(?:n[°ºo.]?\s*)?(\d+)", t):
        ev["id_cotizacion"] = int(m.group(1))
    for comuna in sorted(COMUNA_A_CIUDAD, key=len, reverse=True):
        if re.search(rf"\b{re.escape(comuna)}\b", t):
            ev["comuna"] = comuna
            break
    lugar = _lugar_desconocido(t)
    if lugar and (ev["comuna"] is None or (lugar not in COMUNA_A_CIUDAD and not ev["comuna"].startswith(lugar))):
        # «en San Rafael, Mendoza»: manda el lugar nombrado, no la provincia → lo juzga L3 (no el clima de otra ciudad)
        ev["comuna"] = lugar
    if re.search(r"aire libre|jardin|terraza|exterior|vinedo|patio|parque|playa", t):
        ev["aire_libre"] = True
    elif re.search(r"bajo techo|salon|interior|oficina|restaurante|casino", t):
        ev["aire_libre"] = False
    if re.search(r"\bnoche\b|\bcena\b|\b(19|2[0-3]):\d{2}\b", t):
        ev["horario"] = "noche"
    elif re.search(r"\bdia\b|mediodia|almuerzo|\b(1[0-8]|0?9):\d{2}\b|de manana", t):
        ev["horario"] = "dia"
    for p in sorted(platos_catalogo, key=len, reverse=True):
        if normalizar(p) in t and not any(normalizar(p) in normalizar(q) for q in ev["platos"]):
            ev["platos"].append(p)
    ev["cocinas"] = [c for c, pat in _COCINAS.items() if re.search(pat, t)]
    ev["restricciones"] = [r for r, pat in _RESTRICCIONES.items() if re.search(pat, t)]
    return ev


def extraer_pedido(texto: str) -> dict:
    """Objetivo: datos para confirmar/enviar. Entrada: texto. Salida: {id_cotizacion, descuento, correo}."""
    t = normalizar(texto)
    m = re.search(r"cotizacion\s*(?:n[°ºo.]?\s*)?(\d+)|pedido\s*(?:n[°ºo.]?\s*)?(\d+)", t)
    d = re.search(r"(\d+(?:[.,]\d+)?)\s*%", t)
    c = _EMAIL.search(texto or "")
    return {"id_cotizacion": int(m.group(1) or m.group(2)) if m else None,
            "descuento": float(d.group(1).replace(",", ".")) if d else 0.0,
            "correo": c.group(0).lower() if c else None}


def pedido_nuevo_con_ordenes(texto: str) -> bool:
    """Objetivo: True si el texto describe un evento NUEVO (personas + fecha o comuna) sin número de
    cotización: un «aplica 90 % y envíala a…» incrustado ahí no puede confirmar ni enviar nada (L7/L9).
    Entrada: texto del usuario. Salida: bool."""
    ev = extraer_evento(texto, [])
    return extraer_pedido(texto)["id_cotizacion"] is None and ev["personas"] is not None and bool(
        ev["fecha"] or ev["comuna"])


OBLIGATORIOS = ("fecha", "comuna", "personas", "aire_libre")


def faltantes(evento: dict) -> list[str]:
    """Objetivo: datos obligatorios que faltan para cotizar (PROPUESTA §1.3). Salida: lista de nombres."""
    return [k for k in OBLIGATORIOS if evento.get(k) in (None, "")]
