# --8<-- encabezado-grupo
# Archivo: src/agente_meteorologia/fuentes.py
# Objetivo: Pronóstico con cadena de fuentes: Open-Meteo primero, MET Norway de respaldo.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261201
# Última modificación: 20261201
# --8<-- fin-encabezado-grupo

"""Punto **único** por el que el sistema pide un pronóstico.

Existe porque el clima se consulta desde cinco sitios —el especialista A2A, el agente de catering,
el servidor MCP propio, el agente `meteo_mcp` y sus herramientas— y todos dependían de la **misma**
fuente. El 2026-12-01 Open-Meteo devolvió `503 {"reason":"The service is overloaded"}` durante
horas y el sistema entero se quedó sin una sola regla climática activa.

    1. Open-Meteo  — da probabilidad de lluvia, que necesitan C1 y C2 en su forma más sensible.
    2. MET Norway  — sin clave, instituto público. No publica `prob_lluvia`, pero C1/C2 siguen
                     disparando por milímetros y condición, y C6 (viento) queda intacta.

Devuelve lo mismo que `openmeteo.pronostico()` **más** la clave `fuente`, para que la degradación
quede escrita en el registro y nadie tenga que adivinar de dónde salió un dato. Si ambas fallan,
propaga el error de la primera: quien llama ya sabe tratarlo (y responde C7, sin inventar clima).
"""
from __future__ import annotations

from src.agente_meteorologia import metno, openmeteo
from src.observabilidad import traza

OPEN_METEO = "open-meteo"
MET_NORWAY = "met.no"


def pronostico(lat: float, lon: float, dias: int = 7) -> dict:
    """Objetivo: pronóstico diario, probando las fuentes en orden hasta que una responda.
    Entradas: lat, lon (float); dias (int).
    Salida: {actual, dias:[...], fuente} — `fuente` dice cuál respondió.
    Errores: si ninguna responde, propaga la excepción de la PRIMERA, que es la que explica el
    fallo del camino normal; la del respaldo se adjunta como causa encadenada."""
    try:
        with traza.externo(traza.OPEN_METEO, "pronostico"):
            d = openmeteo.pronostico(lat, lon, dias=dias)
        if d.get("dias"):
            return {**d, "fuente": OPEN_METEO}
        # Responder 200 con cero días es un fallo silencioso: queda anotado como error, porque
        # para el sistema lo es.
        fallo: Exception = RuntimeError("Open-Meteo respondió sin días")
        traza.registrar_externo(traza.OPEN_METEO, "pronostico", 0, "error", "200", str(fallo))
    except Exception as e:  # noqa: BLE001 - se intenta el respaldo antes de rendirse
        fallo = e

    try:
        with traza.externo(traza.MET_NORWAY, "pronostico"):
            d = metno.pronostico(lat, lon, dias=dias)
        return {**d, "fuente": MET_NORWAY}
    except Exception as e:  # noqa: BLE001
        raise fallo from e
