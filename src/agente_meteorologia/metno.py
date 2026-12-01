# --8<-- encabezado-grupo
# Archivo: src/agente_meteorologia/metno.py
# Objetivo: Pronóstico de respaldo desde MET Norway (api.met.no), sin clave, con el mismo contrato que openmeteo.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261201
# Última modificación: 20261201
# --8<-- fin-encabezado-grupo

"""Pronóstico de **respaldo** desde el Instituto Meteorológico Noruego (`api.met.no`).

Por qué existe: Open-Meteo es gratuito y **se sobrecarga** —el 2026-12-01 devolvió
`503 {"reason":"The service is overloaded"}` durante horas, dejando al sistema sin ninguna regla
climática activa—. MET Norway comparte la propiedad que nos importa (**sin API key**, nada que
caduque o se revoque) y la mejora: es un organismo público con términos de uso estables.

**Devuelve exactamente la misma forma que `openmeteo.pronostico()`**, para que todo lo de aguas
abajo —reglas C1–C8, cotización, registro— funcione sin enterarse de qué fuente respondió. Los
símbolos de met.no se traducen a **códigos WMO**, así que el texto de la condición sale del mismo
vocabulario de siempre y la regla C1, que busca «lluvia/chubasco/tormenta» en ese texto, sigue
disparando igual.

**Diferencia honesta con Open-Meteo:** met.no **no publica probabilidad de precipitación**, así que
`prob_lluvia` viene en `None`. No apaga ninguna regla: C1 y C2 siguen disparando por milímetros y
por condición, y C6 (viento) queda intacta. La propuesta §3.5 ya contemplaba este caso.

**Condición de uso:** met.no **exige** un `User-Agent` identificatorio con forma de contacto y
bloquea los genéricos. Se configura con `METNO_USER_AGENT`.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime
from zoneinfo import ZoneInfo

from src.agente_meteorologia.openmeteo import TZ, condicion, dia_semana

URL = "https://api.met.no/weatherapi/locationforecast/2.0/complete"
USER_AGENT = os.environ.get(
    "METNO_USER_AGENT",
    "CateringSaboresDeChile/1.0 (trabajo final curso 2; etmunoz@gmail.com)",
)

# Símbolo de met.no → código WMO, para reutilizar el vocabulario del proyecto. Se comparan sin el
# sufijo _day/_night/_polartwilight, que solo dice si es de día o de noche.
_SIMBOLO_WMO = {
    "clearsky": 0, "fair": 1, "partlycloudy": 2, "cloudy": 3,
    "fog": 45,
    "lightrainshowers": 80, "rainshowers": 81, "heavyrainshowers": 82,
    "lightrain": 61, "rain": 63, "heavyrain": 65,
    "lightsleet": 66, "sleet": 66, "heavysleet": 67,
    "lightsleetshowers": 80, "sleetshowers": 81, "heavysleetshowers": 82,
    "lightsnow": 71, "snow": 73, "heavysnow": 75,
    "lightsnowshowers": 85, "snowshowers": 85, "heavysnowshowers": 86,
}


def _wmo(simbolo: str | None) -> int | None:
    """Objetivo: traducir un `symbol_code` de met.no al código WMO equivalente.
    Entradas: simbolo (str | None), p. ej. 'heavyrain_day' o 'rain_and_thunder'.
    Salida: int | None — el código WMO, o None si no se reconoce."""
    if not simbolo:
        return None
    base = simbolo.split("_day")[0].split("_night")[0].split("_polartwilight")[0]
    if base.endswith("_and_thunder"):  # met.no marca la tormenta como sufijo
        return 95
    return _SIMBOLO_WMO.get(base)


def _peor(codigos: list[int]) -> int | None:
    """Objetivo: elegir el código que representa el día. Entre varios bloques de 6 h se queda con
    el de mayor severidad, porque una cotización al aire libre se decide por lo peor que puede
    pasar, no por el promedio. Entradas: codigos (list[int]). Salida: int | None."""
    return max(codigos) if codigos else None


def _get(lat: float, lon: float) -> dict:
    """Objetivo: pedir el pronóstico a met.no con el User-Agent que exigen sus términos.
    Entradas: lat, lon (float). Salida: dict — la respuesta JSON.
    Errores: propaga `urllib.error.HTTPError`/`URLError` si la fuente falla."""
    q = urllib.parse.urlencode({"lat": round(lat, 4), "lon": round(lon, 4)})
    req = urllib.request.Request(f"{URL}?{q}", headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def pronostico(lat: float, lon: float, dias: int = 7) -> dict:
    """Objetivo: pronóstico diario desde met.no, con el MISMO contrato que `openmeteo.pronostico`.
    Entradas: lat, lon (float); dias (int) cuántos días devolver.
    Salida: {actual:{temp_c,codigo,condicion}, dias:[{fecha, dia, min_c, max_c, precip_mm, codigo,
    condicion, prob_lluvia, viento_kmh}]}. `prob_lluvia` es siempre None: met.no no la publica.
    Errores: propaga los de red, igual que `openmeteo.pronostico`."""
    d = _get(lat, lon)
    serie = d.get("properties", {}).get("timeseries", [])
    tz = ZoneInfo(TZ)

    por_dia: dict[str, dict] = defaultdict(
        lambda: {"max": [], "min": [], "precip": 0.0, "viento": [], "codigos": []})
    for punto in serie:
        try:
            cuando = datetime.fromisoformat(punto["time"].replace("Z", "+00:00")).astimezone(tz)
        except Exception:  # noqa: BLE001 - un punto con hora inválida no invalida el resto
            continue
        clave = cuando.date().isoformat()
        acc = por_dia[clave]
        datos = punto.get("data", {})
        inst = (datos.get("instant") or {}).get("details", {})
        if (v := inst.get("wind_speed")) is not None:
            acc["viento"].append(v * 3.6)  # met.no da m/s; el proyecto trabaja en km/h
        if (t := inst.get("air_temperature")) is not None:
            acc["max"].append(t)
            acc["min"].append(t)
        # La lluvia se suma de ventanas que NO se solapen. met.no da puntos horarios con
        # `next_1_hours` Y `next_6_hours` a la vez durante los primeros ~2,5 días: tomar la de 6 h
        # ahí contaría cada ventana seis veces (se vieron 101 mm donde había ~17). Por eso manda la
        # de 1 h cuando existe, y la de 6 h solo en el tramo donde los puntos ya van cada 6 horas.
        bloque = datos.get("next_1_hours") or datos.get("next_6_hours") or {}
        det = bloque.get("details", {})
        acc["precip"] += det.get("precipitation_amount") or 0.0
        if (cod := _wmo((bloque.get("summary") or {}).get("symbol_code"))) is not None:
            acc["codigos"].append(cod)
        # Las máximas y mínimas del bloque de 6 h sí pueden leerse siempre: son extremos, no
        # acumulados, así que repetirlos no distorsiona el min()/max() del día.
        seis = (datos.get("next_6_hours") or {}).get("details", {})
        if (mx := seis.get("air_temperature_max")) is not None:
            acc["max"].append(mx)
        if (mn := seis.get("air_temperature_min")) is not None:
            acc["min"].append(mn)

    dias_list = []
    for fecha in sorted(por_dia)[:max(1, dias)]:
        a = por_dia[fecha]
        if not a["max"]:  # un día sin temperaturas no se inventa: se omite
            continue
        cod = _peor(a["codigos"])
        dias_list.append({
            "fecha": fecha, "dia": dia_semana(fecha),
            "min_c": round(min(a["min"]), 1), "max_c": round(max(a["max"]), 1),
            "precip_mm": round(a["precip"], 1),
            "codigo": cod, "condicion": condicion(cod),
            "prob_lluvia": None,          # met.no no la publica; las reglas usan mm y condición
            "viento_kmh": round(max(a["viento"]), 1) if a["viento"] else None,
        })

    primero = serie[0]["data"]["instant"]["details"] if serie else {}
    cod_actual = _wmo(((serie[0]["data"].get("next_1_hours") or {}).get("summary") or {}).get("symbol_code")) if serie else None
    return {
        "actual": {"temp_c": primero.get("air_temperature"), "codigo": cod_actual,
                   "condicion": condicion(cod_actual)},
        "dias": dias_list,
    }
