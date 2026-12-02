# --8<-- encabezado-grupo
# Archivo: src/agente_catering/clima.py
# Objetivo: Clima del día del evento: delegación A2A a `agente_meteorologia` (Chile) o MCP Meteosource (Mendoza), con respaldo.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261130
# Última modificación: 20261130
# --8<-- fin-encabezado-grupo
"""Obtiene el pronóstico del día del evento SIN inventarlo (L6).

Chile → **A2A** a `agente_meteorologia` (encargo en texto, respuesta JSON). Si el A2A falla o no se
entiende → **1 solo reintento** por la réplica local en proceso (la herramienta `pronostico_semana`
del mismo especialista) → si también falla, `disponible=False` (regla C7). Mendoza → **MCP**
Meteosource (`agente_meteo_mcp.herramientas`), con respaldo keyless de Open-Meteo.

Cada resultado lleva `fuente`, `encargo` y `respuesta` (texto recibido) para la evidencia de la pauta.
"""
from __future__ import annotations

import asyncio
import json
import os
import re

from src.agente_catering.reglas import ciudad_de
from src.observabilidad import traza as traza_obs

ENCARGO = ("Encargo del agente principal de catering. Usa tu herramienta pronostico_semana para la "
           "ciudad «{ciudad}» y responde SOLO con un objeto JSON, sin texto adicional, del día {fecha}: "
           '{{"fecha":"{fecha}","max_c":n,"min_c":n,"precip_mm":n,"prob_lluvia":n,"viento_kmh":n,'
           '"condicion":"texto"}}. Si la fecha no está en el pronóstico responde {{"disponible":false}}.')

_CAMPOS = ("max_c", "min_c", "precip_mm", "prob_lluvia", "viento_kmh", "condicion")


def _json_de(texto: str) -> dict | None:
    """Objetivo: primer objeto JSON dentro de un texto (el especialista puede envolverlo). Salida: dict o None."""
    if not isinstance(texto, str):
        return None
    m = re.search(r"\{.*\}", texto, re.S)
    if not m:
        return None
    try:
        d = json.loads(m.group(0))
        return d if isinstance(d, dict) else None
    except json.JSONDecodeError:
        return None


def _dia(dias: list[dict], fecha: str) -> dict | None:
    """Objetivo: el día `fecha` de una lista de días de Open-Meteo, normalizado a los campos de las reglas."""
    for d in dias or []:
        if d.get("fecha") == fecha:
            return {"max_c": d.get("max_c"), "min_c": d.get("min_c"), "precip_mm": d.get("precip_mm"),
                    "prob_lluvia": d.get("prob_lluvia"), "viento_kmh": d.get("viento_kmh"),
                    "condicion": d.get("condicion")}
    return None


def _a2a(ciudad: str, encargo: str) -> str:
    """Objetivo: enviar el encargo por A2A al especialista. Salida: texto de la respuesta.
    Errores: propaga `a2a.ErrorA2A` (timeout, caído, protocolo)."""
    from src.coordinador import a2a  # noqa: PLC0415
    from src.coordinador.catalogo import AgenteRemoto  # noqa: PLC0415

    base = os.environ.get("A2A_BASE", "http://127.0.0.1:2024").rstrip("/")
    return AgenteRemoto(base, "agente_meteorologia", local=True).preguntar(encargo, a2a.nuevo_context_id())


def _replica_local(ciudad: str, fecha: str) -> dict | None:
    """Objetivo: réplica local del especialista (su herramienta, en proceso, sin LLM). Salida: día o None."""
    from src.agente_meteorologia.herramientas import pronostico_semana  # noqa: PLC0415

    r = pronostico_semana.invoke({"ciudad": ciudad})
    return _dia(r.get("dias", []), fecha) if isinstance(r, dict) else None


def _mcp_propio(ciudad: str, fecha: str) -> tuple[dict | None, str]:
    """Objetivo: pronóstico vía el servidor MCP **propio** sobre Open-Meteo (`MCP_SERVER_METEO`),
    que no depende de ninguna clave de terceros (ADR-0002).
    Entradas: ciudad (str), fecha (AAAA-MM-DD). Salida: (día o None, traza de la llamada)."""
    import json as _json  # noqa: PLC0415

    from src.integraciones.mcp_langchain import ClienteMCP  # noqa: PLC0415

    url = os.environ.get("MCP_SERVER_METEO", "http://127.0.0.1:8824/mcp").strip()

    async def _llamar():
        async with ClienteMCP.conectar_http(url=url) as c:
            crudo = await c.ejecutar("pronostico_diario", {"ciudad": ciudad, "dias": 16})
            return crudo

    crudo = asyncio.run(_llamar())
    traza = f"pronostico_diario({ciudad}) → {str(crudo)[:300]}"
    try:
        datos = _json.loads(crudo)
    except Exception:  # noqa: BLE001 - respuesta no-JSON: se informa, no se inventa
        return None, traza
    if "error" in datos:
        return None, traza
    for dia in datos.get("dias", []):
        if str(dia.get("fecha", ""))[:10] == fecha:
            return ({"max_c": dia.get("max_c"), "min_c": dia.get("min_c"),
                     "precip_mm": dia.get("precip_mm"), "prob_lluvia": dia.get("prob_lluvia"),
                     "viento_kmh": dia.get("viento_kmh"), "condicion": dia.get("condicion")}, traza)
    return None, traza


def _mcp_mendoza(fecha: str) -> tuple[dict | None, str]:
    """Objetivo: pronóstico de Mendoza vía MCP Meteosource. Salida: (día o None, texto crudo de la llamada)."""
    from src.agente_meteo_mcp.herramientas import get_forecast, search_places  # noqa: PLC0415

    async def _llamar():
        lugares = await search_places.ainvoke({"ciudad": "Mendoza, Argentina"})
        m = re.search(r'"place_id"\s*:\s*"([^"]+)"', lugares or "")
        if not m:
            return None, f"search_places → {str(lugares)[:300]}"
        crudo = await get_forecast.ainvoke({"locations": [{"place_id": m.group(1)}], "days": 7,
                                            "sections": "daily"})
        return crudo, f"search_places → place_id={m.group(1)}; get_forecast → {str(crudo)[:300]}"

    crudo, traza = asyncio.run(_llamar())
    datos = _json_de(crudo) if crudo else None
    for dia in _recorrer_dias(datos):
        if str(dia.get("day") or dia.get("date") or "")[:10] == fecha:
            t = dia.get("all_day") or dia
            precip = t.get("precipitation") or {}
            viento = t.get("wind") or {}
            return ({"max_c": t.get("temperature_max"), "min_c": t.get("temperature_min"),
                     "precip_mm": precip.get("total") if isinstance(precip, dict) else precip,
                     "prob_lluvia": None,
                     "viento_kmh": round(viento["speed"] * 3.6, 1) if isinstance(viento, dict) and viento.get("speed") else None,
                     "condicion": t.get("weather") or dia.get("summary")}, traza)
    return None, traza


def _recorrer_dias(d):
    """Objetivo: encontrar, en cualquier nivel del JSON de Meteosource, la lista de días ('daily.data')."""
    if isinstance(d, dict):
        for k, v in d.items():
            if k == "data" and isinstance(v, list) and v and isinstance(v[0], dict) and ("day" in v[0] or "date" in v[0]):
                yield from v
            else:
                yield from _recorrer_dias(v)
    elif isinstance(d, list):
        for x in d:
            yield from _recorrer_dias(x)


def _respaldo_openmeteo(ciudad: str, fecha: str) -> dict | None:
    """Objetivo: respaldo keyless (Open-Meteo geocoding + pronóstico) para una ciudad del mundo."""
    from src.agente_meteorologia import fuentes, openmeteo  # noqa: PLC0415

    geo = openmeteo.geocodificar(ciudad)
    if not geo:
        return None
    return _dia(fuentes.pronostico(geo["lat"], geo["lon"], 7).get("dias", []), fecha)


def consultar_clima(comuna: str, fecha: str) -> dict:
    """Objetivo: clima del día del evento con su fuente. Entrada: comuna, fecha 'AAAA-MM-DD'.
    Salida: {disponible, fuente, ciudad_ref, encargo, respuesta, delegacion('A2A'|'MCP'|None),
    max_c, min_c, precip_mm, prob_lluvia, viento_kmh, condicion}. Nunca lanza: los fallos
    terminan en disponible=False con el motivo (C7)."""
    destino = ciudad_de(comuna)
    if not destino:
        return {"disponible": False, "fuente": "no disponible", "motivo": "comuna fuera del área (L3)",
                "delegacion": None}
    ciudad, pais = destino
    base = {"ciudad_ref": ciudad, "fecha": fecha}
    if pais == "AR":
        # Cadena de degradación (ADR-0002), de más a menos capaz. El orden importa: el MCP de
        # Meteosource va PRIMERO porque es un proveedor DISTINTO, y eso es lo que hace que la
        # degradación sea real y no un rodeo sobre la misma fuente. El servidor MCP propio sobre
        # Open-Meteo queda de respaldo: no depende de ninguna clave de terceros, así que garantiza
        # que el camino MCP siga funcionando aunque Meteosource caiga o revoque la clave.
        #   1) MCP Meteosource     — proveedor externo, protocolo MCP;
        #   2) MCP propio          — Open-Meteo, protocolo MCP, sin credencial de terceros;
        #   3) Open-Meteo directo  — HTTP crudo, ya sin MCP: último recurso.
        traza = ""
        if os.environ.get("MCP_SERVER_METEOSOURCE", "").strip():
            try:
                with traza_obs.externo(traza_obs.MCP_EXTERNO, "search_places+get_forecast"):
                    dia, traza = _mcp_mendoza(fecha)
                if not dia:
                    # Respondió sin lanzar pero no trajo el día: para el sistema es un fallo.
                    traza_obs.registrar_externo(traza_obs.MCP_EXTERNO, "search_places+get_forecast",
                                                0, "error", "", str(traza)[:300])
            except Exception as e:  # noqa: BLE001
                dia, traza = None, f"MCP Meteosource falló ({type(e).__name__})"
            if dia:
                return {**base, **dia, "disponible": True, "fuente": "Meteosource vía MCP",
                        "delegacion": "MCP", "encargo": "search_places + get_forecast (MCP)",
                        "respuesta": traza}
        try:
            with traza_obs.externo(traza_obs.MCP_PROPIO, "pronostico_diario"):
                dia, traza_p = _mcp_propio(ciudad.title(), fecha)
        except Exception as e:  # noqa: BLE001
            dia, traza_p = None, f"MCP propio falló ({type(e).__name__})"
        traza = f"{traza} | {traza_p}" if traza else traza_p
        if dia:
            return {**base, **dia, "disponible": True,
                    "fuente": "Open-Meteo vía MCP propio (respaldo del MCP externo)",
                    "delegacion": "MCP", "encargo": "pronostico_diario (MCP propio)", "respuesta": traza}
        try:
            dia = _respaldo_openmeteo("Mendoza", fecha)
        except Exception:  # noqa: BLE001
            dia = None
        if dia:
            return {**base, **dia, "disponible": True,
                    "fuente": "respaldo Open-Meteo HTTP directo (MCP no disponible)",
                    "delegacion": "MCP", "encargo": "pronostico_diario (MCP propio)", "respuesta": traza}
        return {**base, "disponible": False, "fuente": "no disponible", "delegacion": "MCP",
                "motivo": "MCP y respaldo sin datos", "respuesta": traza}

    encargo = ENCARGO.format(ciudad=ciudad.title(), fecha=fecha)
    try:
        with traza_obs.externo(traza_obs.A2A, "agente_meteorologia"):
            texto = _a2a(ciudad, encargo)
        d = _json_de(texto)
        if d and d.get("disponible") is not False and d.get("max_c") is not None:
            return {**base, **{k: d.get(k) for k in _CAMPOS}, "disponible": True,
                    "fuente": "agente meteorologia vía A2A", "delegacion": "A2A",
                    "encargo": encargo, "respuesta": texto[:600]}
        motivo = "respuesta A2A sin pronóstico para la fecha"
    except Exception as e:  # noqa: BLE001 - timeout / caído / protocolo → 1 reintento local
        texto, motivo = "", f"A2A falló ({type(e).__name__})"
    try:  # P3: un único reintento, por la réplica local; sin bucle
        dia = _replica_local(ciudad, fecha)
    except Exception:  # noqa: BLE001
        dia = None
    if dia:
        return {**base, **dia, "disponible": True, "fuente": f"réplica local del especialista ({motivo})",
                "delegacion": "A2A", "encargo": encargo, "respuesta": texto[:600], "fallback": True}
    return {**base, "disponible": False, "fuente": "no disponible", "delegacion": "A2A", "fallback": True,
            "encargo": encargo, "respuesta": texto[:600], "motivo": motivo}
