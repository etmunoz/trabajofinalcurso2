# --8<-- encabezado-grupo
# Archivo: tests/test_restricciones_alergenos.py
# Objetivo: Fijar que el filtro de alérgenos no deje pasar un plato por cómo se escribió la restricción.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261203
# Última modificación: 20261203
# --8<-- fin-encabezado-grupo

"""Pruebas del filtro de restricciones del **catálogo**, el que usa `verificar_restricciones`.

**Por qué existe este archivo.** El filtro comparaba contra la clave literal «sin gluten». Una
restricción escrita de otra forma —`["gluten", "mani"]`, que es como puede llegar desde el modelo
que extrae los datos del pedido— **no filtraba nada y no avisaba**: devolvía los 40 platos del
catálogo, *Pollo con maní* incluido.

Lo encontró Fabio Durán revisando el sistema en vivo, en el grafo. Esto cubre el **otro** camino,
el de las cotizaciones, que tenía el mismo defecto y no estaba en su reporte.

El criterio de fondo: ante una restricción que no entiende, un filtro de alérgenos no puede
**fallar abierto**. O la aplica, o dice que no sabe aplicarla.
"""
from __future__ import annotations

import pytest

from src.agente_catering.herramientas import platos_validos, restricciones_no_reconocidas
from src.agente_catering.reglas import restriccion_canonica

CON_MANI = "Pollo con maní"


@pytest.mark.parametrize("restriccion", ["sin mani", "sin maní", "SIN MANÍ", "libre de mani",
                                         "no mani", "mani", "maní"])
def test_el_plato_con_mani_se_excluye_se_escriba_como_se_escriba(restriccion):
    """REGRESIÓN. Siete formas de pedir lo mismo; antes solo una filtraba."""
    nombres = [p["nombre"] for p in platos_validos([restriccion])]
    assert CON_MANI not in nombres, f"«{restriccion}» dejó pasar {CON_MANI}"


def test_sin_el_prefijo_da_exactamente_lo_mismo_que_con_el():
    """Lo que llega del modelo puede traer el «sin» o no: el resultado no puede depender de eso."""
    con = [p["nombre"] for p in platos_validos(["sin gluten", "sin mani"])]
    sin = [p["nombre"] for p in platos_validos(["gluten", "mani"])]
    assert con == sin and len(con) < 40


def test_una_restriccion_desconocida_se_informa_en_vez_de_ignorarse():
    """El defecto no era no saber filtrar «lactosa»: era **callarlo** y devolver todo como si
    cumpliera. Quien reciba esta salida tiene que poder enterarse."""
    assert restricciones_no_reconocidas(["sin lactosa"]) == ["sin lactosa"]
    assert restricciones_no_reconocidas(["sin gluten", "vegano"]) == []


def test_la_herramienta_pone_el_aviso_en_su_salida():
    """`verificar_restricciones` es lo que lee el modelo: el aviso tiene que viajar ahí."""
    from src.agente_catering.herramientas import verificar_restricciones

    salida = verificar_restricciones.invoke({"restricciones": ["sin lactosa"], "cocina": None})
    assert "no_reconocidas" in salida and "lactosa" in salida
    assert "no supongas" in salida


def test_las_dietas_siguen_funcionando():
    """El arreglo toca el prefijo de negación; vegano y vegetariano no lo llevan y no se rompen."""
    veg = [p["nombre"] for p in platos_validos(["vegetariano"])]
    assert veg and CON_MANI not in veg
    assert restricciones_no_reconocidas(["vegano"]) == []


@pytest.mark.parametrize(("entrada", "esperado"), [
    ("sin gluten", "gluten"), ("libre de gluten", "gluten"), ("no gluten", "gluten"),
    ("Sin Maní", "mani"), ("  SIN  MANI ", "mani"), ("vegano", "vegano"),
])
def test_la_forma_canonica_es_la_misma_para_los_dos_filtros(entrada, esperado):
    """Vive en `reglas` a propósito: el filtro del catálogo y el del grafo tienen que compartirla,
    porque tenerla duplicada fue lo que dejó uno arreglado y el otro no."""
    assert restriccion_canonica(entrada) == esperado
