# --8<-- encabezado-grupo
# Archivo: tests/test_salud_externa.py
# Objetivo: Cubrir el registro de llamadas a terceros y el resumen de salud por servicio.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261202
# Última modificación: 20261202
# --8<-- fin-encabezado-grupo

"""Pruebas de la fase 3: **qué servicio externo no funciona**, con historia.

El sistema depende de siete cosas que no controla: Gemini, Open-Meteo, MET Norway, el A2A del
especialista, dos servidores MCP, el SMTP y el Redis del RAG. Cuando algo va mal, la pregunta
siempre es la misma —*¿somos nosotros o es el tercero?*— y hasta ahora se contestaba mirando logs
a mano.

Lo que estas pruebas fijan, en orden de importancia:

1. **La medición no cambia la degradación.** `externo()` anota el fallo y **vuelve a lanzar**: el
   que llamaba tiene que seguir cayendo a MET Norway, a la réplica local o a C7.
2. **Un 200 inútil cuenta como error.** Open-Meteo respondiendo sin días, o el MCP sin traer el
   día pedido, son fallos aunque no lancen.
3. **El resumen sirve para decidir**: porcentaje de error, latencia y el último error de cada
   servicio.
"""
import urllib.error

import pytest

from src.agente_meteorologia import fuentes
from src.config import almacen
from src.observabilidad import traza


@pytest.fixture(autouse=True)
def limpio():
    traza._ORDEN.clear()
    traza.ejecucion_actual.set("")
    try:
        with almacen.conn(traza.DDL, traza._FIRMA) as db:
            db.execute("DELETE FROM externos")
            db.execute("DELETE FROM pasos")
    except Exception:  # noqa: BLE001
        pass
    yield


# --- medir no puede cambiar el comportamiento ---------------------------------------------------
def test_el_error_se_anota_y_la_excepcion_sigue_su_camino():
    """LA propiedad: si `externo()` se tragara la excepción, el sistema dejaría de degradar."""
    with pytest.raises(urllib.error.HTTPError):
        with traza.externo(traza.OPEN_METEO, "pronostico"):
            raise urllib.error.HTTPError("u", 503, "overloaded", {}, None)
    fila = traza.llamadas_externas()[0]
    assert fila["servicio"] == traza.OPEN_METEO and fila["resultado"] == "error"
    assert fila["codigo"] == "503", "el codigo HTTP se guarda: distingue un 503 de un 401"


def test_si_la_base_falla_no_se_lanza(monkeypatch):
    monkeypatch.setattr(traza.almacen, "conn", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("caido")))
    traza.registrar_externo(traza.SMTP, "enviar", 10)         # no lanza
    with traza.externo(traza.REDIS, "buscar"):                 # tampoco
        pass
    assert traza.salud_externa() == [] and traza.llamadas_externas() == []


# --- un 200 inútil es un fallo -------------------------------------------------------------------
def test_una_respuesta_sin_datos_cuenta_como_error(monkeypatch):
    """Open-Meteo devolviendo 200 con cero días no lanza, pero para el sistema es una caída: si no
    se contara, la salud diría 0 % de error mientras nadie recibe pronóstico."""
    monkeypatch.setattr(fuentes.openmeteo, "pronostico", lambda *a, **k: {"dias": [], "actual": {}})
    monkeypatch.setattr(fuentes.metno, "pronostico",
                        lambda *a, **k: {"dias": [{"fecha": "x"}], "actual": {}})
    assert fuentes.pronostico(-33.4, -70.6)["fuente"] == fuentes.MET_NORWAY
    por = {f["servicio"]: f for f in traza.salud_externa()}
    assert por[traza.OPEN_METEO]["errores"] == 1
    assert por[traza.MET_NORWAY]["errores"] == 0


# --- la cadena del clima queda escrita ----------------------------------------------------------
def test_la_caida_de_open_meteo_y_el_relevo_de_metno_quedan_los_dos(monkeypatch):
    """Es la historia que importa: no solo que met.no respondió, sino que el primario falló."""
    def cae(*a, **k):
        raise urllib.error.HTTPError("u", 503, "overloaded", {}, None)
    monkeypatch.setattr(fuentes.openmeteo, "pronostico", cae)
    monkeypatch.setattr(fuentes.metno, "pronostico",
                        lambda *a, **k: {"dias": [{"fecha": "y"}], "actual": {}})
    assert fuentes.pronostico(-33.4, -70.6)["fuente"] == fuentes.MET_NORWAY
    servicios = [(f["servicio"], f["resultado"]) for f in traza.llamadas_externas()]
    assert (traza.OPEN_METEO, "error") in servicios
    assert (traza.MET_NORWAY, "ok") in servicios


def test_con_el_primario_sano_no_se_anota_el_respaldo(monkeypatch):
    monkeypatch.setattr(fuentes.openmeteo, "pronostico",
                        lambda *a, **k: {"dias": [{"fecha": "x"}], "actual": {}})
    monkeypatch.setattr(fuentes.metno, "pronostico",
                        lambda *a, **k: pytest.fail("no debió llamarse"))
    fuentes.pronostico(-33.4, -70.6)
    assert [f["servicio"] for f in traza.llamadas_externas()] == [traza.OPEN_METEO]


# --- el resumen -----------------------------------------------------------------------------------
def test_salud_externa_resume_y_pone_lo_problematico_primero():
    for _ in range(9):
        traza.registrar_externo(traza.GEMINI, "flash", 400)
    traza.registrar_externo(traza.GEMINI, "flash", 9000, "error", "429", "ResourceExhausted: cuota")
    for _ in range(4):
        traza.registrar_externo(traza.REDIS, "buscar", 20)
    filas = traza.salud_externa()
    assert filas[0]["servicio"] == traza.GEMINI, "el que falla va primero"
    g = filas[0]
    assert g["llamadas"] == 10 and g["errores"] == 1 and g["pct_error"] == 10.0
    assert g["p95"] == 9000 and "cuota" in g["ultimo_error"]
    assert g["ultimo_ok"], "también se dice cuándo respondió bien por última vez"
    assert next(f for f in filas if f["servicio"] == traza.REDIS)["pct_error"] == 0.0


def test_el_ultimo_error_es_el_mas_reciente():
    traza.registrar_externo(traza.A2A, "clima", 1, "error", "", "el primero")
    traza.registrar_externo(traza.A2A, "clima", 1, "error", "", "el ultimo")
    assert "el ultimo" in traza.salud_externa()[0]["ultimo_error"]


def test_llamadas_externas_se_puede_filtrar_por_servicio():
    traza.registrar_externo(traza.SMTP, "enviar", 1)
    traza.registrar_externo(traza.REDIS, "buscar", 1)
    assert [f["servicio"] for f in traza.llamadas_externas(servicio=traza.SMTP)] == [traza.SMTP]


# --- enlace con la ejecución ---------------------------------------------------------------------
def test_la_llamada_queda_atada_a_la_ejecucion_en_curso():
    """Sin esto, la salud externa y la traza de una ejecución serían dos historias sueltas: no se
    podría decir «esta cotización tardó 9 s porque Gemini tardó 8»."""
    traza.ejecucion_actual.set("e-99")
    traza.registrar_externo(traza.GEMINI, "flash", 8000)
    assert traza.llamadas_externas()[0]["id_ejecucion"] == "e-99"


def test_sin_contexto_la_llamada_se_guarda_igual():
    """Una llamada fuera de una petición —un script, una carga del RAG— no se descarta: se pierde
    el enlace, no el dato."""
    traza.registrar_externo(traza.REDIS, "cargar", 50)
    assert traza.llamadas_externas()[0]["id_ejecucion"] == ""


# --- poda -----------------------------------------------------------------------------------------
def test_la_poda_alcanza_a_las_dos_tablas():
    traza.registrar("e-1", "nodo", "nodo", 1)
    traza.registrar_externo(traza.SMTP, "enviar", 1)
    assert traza.podar(dias=-1) >= 2, "borra pasos y externos viejos"
    assert traza.llamadas_externas() == [] and traza.pasos_de("e-1") == []
