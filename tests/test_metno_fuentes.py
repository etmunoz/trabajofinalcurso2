# --8<-- encabezado-grupo
# Archivo: tests/test_metno_fuentes.py
# Objetivo: Cubrir el respaldo MET Norway y la cadena de fuentes del pronóstico, sin red.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261201
# Última modificación: 20261201
# --8<-- fin-encabezado-grupo
"""Pruebas de `metno.py` (respaldo sin clave) y de `fuentes.py` (la cadena).

**Sin red**: se sustituye `metno._get` por respuestas fijas con la forma real de met.no, y las
funciones de `fuentes` por dobles. Lo que se prueba es la **traducción** y la **cadena**, no la API.

El caso que más importa es `test_la_lluvia_no_se_cuenta_seis_veces`: met.no entrega puntos horarios
que llevan `next_1_hours` **y** `next_6_hours` a la vez, y sumar el de 6 h en cada uno multiplicaba
la lluvia por seis (se vieron 101 mm donde había ~17). Ese test fija el comportamiento correcto.
"""
from __future__ import annotations

import urllib.error

import pytest

from src.agente_meteorologia import fuentes, metno


def punto(hora: str, temp: float, viento: float = 5.0,
          mm1: float | None = None, mm6: float | None = None,
          simbolo: str | None = None, maxmin: tuple[float, float] | None = None) -> dict:
    """Objetivo: armar un punto de `timeseries` con la forma real de met.no.
    Entradas: hora ISO en Z, temperatura, viento m/s, lluvia de 1 h y de 6 h, símbolo y (max,min).
    Salida: dict — el punto."""
    d: dict = {"instant": {"details": {"air_temperature": temp, "wind_speed": viento}}}
    if mm1 is not None or (simbolo and mm6 is None):
        d["next_1_hours"] = {"details": {"precipitation_amount": mm1 or 0.0},
                             "summary": {"symbol_code": simbolo} if simbolo else {}}
    if mm6 is not None or maxmin:
        det: dict = {"precipitation_amount": mm6 or 0.0}
        if maxmin:
            det["air_temperature_max"], det["air_temperature_min"] = maxmin
        d["next_6_hours"] = {"details": det, "summary": {"symbol_code": simbolo} if simbolo else {}}
    return {"time": hora, "data": d}


def fijar(monkeypatch, serie: list[dict]) -> None:
    monkeypatch.setattr(metno, "_get", lambda lat, lon: {"properties": {"timeseries": serie}})


# --- traducción de símbolos ----------------------------------------------------------------------
@pytest.mark.parametrize(("simbolo", "wmo"), [
    ("clearsky_day", 0), ("partlycloudy_night", 2), ("cloudy", 3),
    ("lightrain_day", 61), ("heavyrain", 65), ("rainshowers_polartwilight", 81),
    ("heavysnow_night", 75), ("fog_day", 45),
    ("rain_and_thunder", 95), ("heavyrainshowers_and_thunder_day", 95),
    (None, None), ("simbolo_inventado", None),
])
def test_simbolos_se_traducen_a_codigos_wmo(simbolo, wmo):
    """Se traduce a WMO para reutilizar el vocabulario del proyecto: así el texto de la condición
    es el mismo de siempre y la regla C1, que busca «lluvia/chubasco/tormenta», sigue disparando."""
    assert metno._wmo(simbolo) == wmo


def test_la_tormenta_gana_sobre_el_resto_del_simbolo():
    """`*_and_thunder` es un sufijo en met.no: la tormenta manda sobre la base del símbolo."""
    assert metno._wmo("lightrainshowers_and_thunder_day") == 95


# --- agregación diaria ---------------------------------------------------------------------------
def test_la_lluvia_no_se_cuenta_seis_veces(monkeypatch):
    """REGRESIÓN. Seis puntos horarios que llevan los dos bloques: el de 1 h (2 mm cada uno) y el
    de 6 h (12 mm, la MISMA lluvia agregada). El día son 12 mm, no 72."""
    serie = [punto(f"2026-12-05T{h:02d}:00:00Z", 20.0, mm1=2.0, mm6=12.0) for h in range(12, 18)]
    fijar(monkeypatch, serie)
    dias = metno.pronostico(-33.45, -70.67)["dias"]
    assert len(dias) == 1
    assert dias[0]["precip_mm"] == 12.0


def test_usa_el_bloque_de_6h_cuando_no_hay_de_1h(monkeypatch):
    """En el tramo lejano del pronóstico los puntos van cada 6 h y solo traen `next_6_hours`:
    ahí sí hay que sumarlos, porque no se solapan."""
    serie = [punto("2026-12-09T12:00:00Z", 18.0, mm6=4.0), punto("2026-12-09T18:00:00Z", 16.0, mm6=3.0)]
    fijar(monkeypatch, serie)
    assert metno.pronostico(-33.45, -70.67)["dias"][0]["precip_mm"] == 7.0


def test_temperaturas_y_viento_del_dia(monkeypatch):
    serie = [punto("2026-12-05T15:00:00Z", 24.0, viento=3.0, mm1=0.0),
             punto("2026-12-05T18:00:00Z", 31.0, viento=9.0, mm1=0.0),
             punto("2026-12-05T21:00:00Z", 19.0, viento=5.0, mm1=0.0)]
    fijar(monkeypatch, serie)
    d = metno.pronostico(-33.45, -70.67)["dias"][0]
    assert d["max_c"] == 31.0 and d["min_c"] == 19.0
    assert d["viento_kmh"] == 32.4        # 9 m/s × 3.6, el máximo del día
    assert d["prob_lluvia"] is None       # met.no no la publica: se dice, no se inventa


def test_se_queda_con_la_condicion_mas_severa(monkeypatch):
    """Una cotización al aire libre se decide por lo peor que puede pasar, no por el promedio."""
    serie = [punto("2026-12-05T12:00:00Z", 20.0, mm1=0.0, simbolo="clearsky_day"),
             punto("2026-12-05T15:00:00Z", 21.0, mm1=5.0, simbolo="heavyrain_day"),
             punto("2026-12-05T18:00:00Z", 19.0, mm1=0.0, simbolo="partlycloudy_day")]
    fijar(monkeypatch, serie)
    d = metno.pronostico(-33.45, -70.67)["dias"][0]
    assert d["codigo"] == 65 and "Lluvia" in d["condicion"]


def test_un_dia_sin_temperaturas_se_omite_en_vez_de_inventarse(monkeypatch):
    fijar(monkeypatch, [{"time": "2026-12-05T12:00:00Z", "data": {"instant": {"details": {}}}}])
    assert metno.pronostico(-33.45, -70.67)["dias"] == []


def test_respeta_el_numero_de_dias_pedido(monkeypatch):
    serie = [punto(f"2026-12-{d:02d}T15:00:00Z", 20.0, mm1=0.0) for d in range(5, 12)]
    fijar(monkeypatch, serie)
    assert len(metno.pronostico(-33.45, -70.67, dias=3)["dias"]) == 3


def test_envia_el_user_agent_que_metno_exige(monkeypatch):
    """met.no bloquea los User-Agent genéricos: es condición de uso, no un detalle."""
    visto = {}

    class _R:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self): return b'{"properties":{"timeseries":[]}}'

    def _urlopen(req, timeout=None):
        visto["ua"] = req.get_header("User-agent")
        return _R()

    monkeypatch.setattr(metno.urllib.request, "urlopen", _urlopen)
    metno.pronostico(-33.45, -70.67)
    assert visto["ua"] and "(" in visto["ua"], "el User-Agent debe identificar y dar contacto"


# --- la cadena de fuentes ------------------------------------------------------------------------
def test_con_open_meteo_sano_no_se_toca_el_respaldo(monkeypatch):
    llamadas = []
    monkeypatch.setattr(fuentes.openmeteo, "pronostico", lambda *a, **k: {"dias": [{"fecha": "x"}], "actual": {}})
    monkeypatch.setattr(fuentes.metno, "pronostico", lambda *a, **k: llamadas.append(1))
    r = fuentes.pronostico(-33.45, -70.67)
    assert r["fuente"] == fuentes.OPEN_METEO and llamadas == []


def test_si_open_meteo_falla_responde_met_norway(monkeypatch):
    """El caso real del 2026-12-01: Open-Meteo devolvió 503 durante horas."""
    def _503(*a, **k):
        raise urllib.error.HTTPError("u", 503, "Service Unavailable", {}, None)
    monkeypatch.setattr(fuentes.openmeteo, "pronostico", _503)
    monkeypatch.setattr(fuentes.metno, "pronostico", lambda *a, **k: {"dias": [{"fecha": "y"}], "actual": {}})
    r = fuentes.pronostico(-33.45, -70.67)
    assert r["fuente"] == fuentes.MET_NORWAY and r["dias"][0]["fecha"] == "y"


def test_una_respuesta_vacia_tambien_dispara_el_respaldo(monkeypatch):
    """Responder 200 con cero días es un fallo silencioso: cuenta como caída."""
    monkeypatch.setattr(fuentes.openmeteo, "pronostico", lambda *a, **k: {"dias": [], "actual": {}})
    monkeypatch.setattr(fuentes.metno, "pronostico", lambda *a, **k: {"dias": [{"fecha": "y"}], "actual": {}})
    assert fuentes.pronostico(-33.45, -70.67)["fuente"] == fuentes.MET_NORWAY


def test_si_ambas_caen_propaga_el_error_de_la_primera(monkeypatch):
    """Quien llama ya sabe tratarlo: responde C7 (sin pronóstico) y no inventa clima (L6)."""
    def _503(*a, **k):
        raise urllib.error.HTTPError("u", 503, "Service Unavailable", {}, None)
    def _timeout(*a, **k):
        raise TimeoutError("met.no tampoco")
    monkeypatch.setattr(fuentes.openmeteo, "pronostico", _503)
    monkeypatch.setattr(fuentes.metno, "pronostico", _timeout)
    with pytest.raises(urllib.error.HTTPError) as exc:
        fuentes.pronostico(-33.45, -70.67)
    assert exc.value.code == 503
    assert isinstance(exc.value.__cause__, TimeoutError)   # la del respaldo queda encadenada
