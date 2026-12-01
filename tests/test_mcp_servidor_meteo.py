# --8<-- encabezado-grupo
# Archivo: tests/test_mcp_servidor_meteo.py
# Objetivo: Cubrir el servidor MCP propio sobre Open-Meteo: contrato de las tools y manejo de fallos.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261130
# Última modificación: 20261130
# --8<-- fin-encabezado-grupo
"""Pruebas del servidor MCP `src/integraciones/mcp_servidor_meteo.py`.

**Sin red**: se sustituyen las tres funciones de `openmeteo` por dobles, porque lo que se prueba
aquí es la **capa de protocolo** (qué tools se publican, con qué esquema, y qué devuelven ante un
fallo), no la red de Open-Meteo, que ya tiene sus propias pruebas.

Las llamadas pasan por `servidor.call_tool(...)`, es decir por el camino real del protocolo MCP,
no invocando la función Python directamente: si el decorador o el esquema se rompieran, estos
tests lo verían.
"""
from __future__ import annotations

import asyncio
import json

import pytest

from src.integraciones import mcp_servidor_meteo as srv

MENDOZA = {"nombre": "Mendoza", "pais": "Argentina", "lat": -32.88946, "lon": -68.84582}
DIA = {"fecha": "2026-12-06", "dia": "domingo", "min_c": 17.8, "max_c": 31.9, "precip_mm": 0.6,
       "codigo": 51, "condicion": "Llovizna débil", "prob_lluvia": 80, "viento_kmh": 24.2}


def llamar(nombre: str, args: dict) -> dict:
    """Objetivo: invocar una tool por el camino real del protocolo y devolver su JSON.
    Entradas: nombre (str) de la tool, args (dict). Salida: dict — el contenido deserializado."""
    r = asyncio.run(srv.servidor.call_tool(nombre, args))
    texto = "".join(c.text for c in r.content if getattr(c, "text", None))
    return json.loads(texto)


# --- contrato del protocolo ----------------------------------------------------------------------
def test_publica_las_tres_herramientas_con_su_esquema():
    """El repertorio y los argumentos obligatorios son el contrato con el cliente."""
    tools = {t.name: t for t in asyncio.run(srv.servidor.list_tools())}
    assert set(tools) == {"buscar_lugar", "pronostico_diario", "clima_historico"}

    esquema = tools["pronostico_diario"].input_schema
    assert set(esquema["properties"]) == {"ciudad", "dias"}
    assert esquema["required"] == ["ciudad"]          # `dias` tiene valor por defecto
    assert tools["clima_historico"].input_schema["required"] == ["ciudad", "fecha"]
    for t in tools.values():
        assert t.description, "cada tool necesita docstring: es lo que lee el modelo"


# --- buscar_lugar --------------------------------------------------------------------------------
def test_buscar_lugar_devuelve_coordenadas(monkeypatch):
    monkeypatch.setattr(srv.openmeteo, "geocodificar", lambda c: MENDOZA)
    assert llamar("buscar_lugar", {"ciudad": "Mendoza, Argentina"}) == MENDOZA


def test_buscar_lugar_ciudad_inexistente_devuelve_error_como_texto(monkeypatch):
    """Regla del proyecto: las herramientas informan el error, no lanzan."""
    monkeypatch.setattr(srv.openmeteo, "geocodificar", lambda c: None)
    r = llamar("buscar_lugar", {"ciudad": "Mordor"})
    assert "error" in r and "Mordor" in r["error"]


def test_el_geocoder_es_difuso_y_por_eso_se_devuelve_el_pais(monkeypatch):
    """Open-Meteo resuelve homónimos reales e inesperados —existe una Narnia en Bangladesh—, así
    que la tool devuelve SIEMPRE el país: quien llama tiene que poder notar el desajuste.
    En el sistema esto no llega a pasar porque L3 acota el área antes de consultar el clima."""
    narnia_bd = {"nombre": "Narnia", "pais": "Bangladesh", "lat": 24.21, "lon": 89.59}
    monkeypatch.setattr(srv.openmeteo, "geocodificar", lambda c: narnia_bd)
    assert llamar("buscar_lugar", {"ciudad": "Narnia"})["pais"] == "Bangladesh"


# --- pronostico_diario ---------------------------------------------------------------------------
def test_pronostico_trae_lugar_y_dias(monkeypatch):
    monkeypatch.setattr(srv.openmeteo, "geocodificar", lambda c: MENDOZA)
    monkeypatch.setattr(srv.openmeteo, "pronostico", lambda lat, lon, dias=7: {"dias": [DIA] * dias})
    r = llamar("pronostico_diario", {"ciudad": "Mendoza", "dias": 3})
    assert r["lugar"]["pais"] == "Argentina"
    assert len(r["dias"]) == 3
    # Los campos que necesitan las reglas C1/C2/C6, que el MCP anterior NO entregaba.
    assert {"prob_lluvia", "viento_kmh", "precip_mm", "max_c", "min_c"} <= set(r["dias"][0])


@pytest.mark.parametrize(("pedidos", "esperado"), [(0, 1), (1, 1), (7, 7), (16, 16), (99, 16), (-3, 1)])
def test_dias_se_acota_al_rango_de_open_meteo(monkeypatch, pedidos, esperado):
    """Open-Meteo admite hasta 16 días: se acota en el servidor en vez de dejar que falle la API."""
    monkeypatch.setattr(srv.openmeteo, "geocodificar", lambda c: MENDOZA)
    monkeypatch.setattr(srv.openmeteo, "pronostico", lambda lat, lon, dias=7: {"dias": [DIA] * dias})
    assert len(llamar("pronostico_diario", {"ciudad": "Mendoza", "dias": pedidos})["dias"]) == esperado


def test_pronostico_con_la_fuente_caida_informa_sin_lanzar(monkeypatch):
    """Si Open-Meteo no responde, el cliente recibe un error legible y NO un clima inventado (L6)."""
    def explota(*a, **k):
        raise TimeoutError("open-meteo no responde")
    monkeypatch.setattr(srv.openmeteo, "geocodificar", lambda c: MENDOZA)
    monkeypatch.setattr(srv.openmeteo, "pronostico", explota)
    r = llamar("pronostico_diario", {"ciudad": "Mendoza"})
    assert "error" in r and "TimeoutError" in r["error"]
    assert "dias" not in r


def test_pronostico_de_ciudad_inexistente_no_consulta_la_fuente(monkeypatch):
    """Sin coordenadas no hay a qué preguntarle: se corta antes de salir a la red."""
    llamadas = []
    monkeypatch.setattr(srv.openmeteo, "geocodificar", lambda c: None)
    monkeypatch.setattr(srv.openmeteo, "pronostico", lambda *a, **k: llamadas.append(1))
    assert "error" in llamar("pronostico_diario", {"ciudad": "Mordor"})
    assert llamadas == []


# --- clima_historico -----------------------------------------------------------------------------
def test_historico_devuelve_lo_observado(monkeypatch):
    obs = {"fecha": "2026-11-01", "dia": "domingo", "min_c": 10.0, "max_c": 22.0,
           "precip_mm": 0.0, "codigo": 0, "condicion": "Despejado"}
    monkeypatch.setattr(srv.openmeteo, "geocodificar", lambda c: MENDOZA)
    monkeypatch.setattr(srv.openmeteo, "observado", lambda lat, lon, fecha: obs)
    r = llamar("clima_historico", {"ciudad": "Mendoza", "fecha": "2026-11-01"})
    assert r["observado"]["max_c"] == 22.0 and r["lugar"]["nombre"] == "Mendoza"


def test_historico_sin_dato_aun_lo_dice(monkeypatch):
    """Una fecha futura o demasiado reciente no tiene observación: se informa, no se inventa."""
    monkeypatch.setattr(srv.openmeteo, "geocodificar", lambda c: MENDOZA)
    monkeypatch.setattr(srv.openmeteo, "observado", lambda lat, lon, fecha: None)
    r = llamar("clima_historico", {"ciudad": "Mendoza", "fecha": "2030-01-01"})
    assert "error" in r and "2030-01-01" in r["error"]
