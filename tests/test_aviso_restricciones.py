# --8<-- encabezado-grupo
# Archivo: tests/test_aviso_restricciones.py
# Objetivo: Fijar que el aviso de lo que el grafo no filtra salga ANTES de la respuesta, no al pie.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261203
# Última modificación: 20261203
# --8<-- fin-encabezado-grupo

"""Pruebas del aviso de restricciones no reconocidas.

**Por qué existe.** El grafo ya decía, al final del bloque del recorrido, que no había sabido
filtrar «lactosa». Pero el texto del modelo —doce líneas más arriba— listaba *Ají de gallina*, que
lleva leche, como si cumpliera. Lo vio Fabio Durán probando en vivo.

Un aviso de alérgenos al pie no cumple su función: quien lee de arriba hacia abajo ya decidió antes
de llegar. Por eso el aviso va **primero** y el recorrido queda al final, donde sustenta lo dicho.
"""
from __future__ import annotations

from src.agente_catering import grafo


def test_el_aviso_nombra_lo_que_no_supo_filtrar():
    d = grafo.consultar(["sin lactosa"], ["peruana"])
    aviso = grafo.aviso_restricciones(d)
    assert "lactosa" in aviso
    assert "no" in aviso.lower()


def test_sin_restricciones_desconocidas_no_hay_aviso():
    """Un aviso que sale siempre deja de leerse."""
    assert grafo.aviso_restricciones(grafo.consultar(["sin gluten"], ["peruana"])) == ""
    assert grafo.aviso_restricciones(grafo.consultar([], [])) == ""


def test_el_aviso_desaconseja_fiarse_de_la_lista():
    """No basta con decir «no lo filtré»: hay que decir qué hacer con la lista que viene abajo."""
    aviso = grafo.aviso_restricciones(grafo.consultar(["sin lactosa"], ["peruana"]))
    assert "no" in aviso.lower() and ("cuenta" in aviso or "cumplan" in aviso)


def test_el_recorrido_sigue_llevando_la_marca():
    """El aviso de arriba no reemplaza la línea del recorrido: el bloque tiene que seguir
    siendo completo por sí solo, porque es lo que se pega en una evidencia."""
    rec = grafo.recorrido_texto(grafo.consultar(["sin lactosa"], ["peruana"]))
    assert "no reconocidas" in rec and "lactosa" in rec


def test_el_caso_de_fabio_queda_advertido():
    """REGRESIÓN del caso concreto: platos peruanos «sin lactosa» incluyen Ají de gallina, que
    lleva leche. El sistema no sabe filtrarlo, y ahora lo dice antes de listarlo."""
    d = grafo.consultar(["sin lactosa"], ["peruana"])
    nombres = [c["receta"] for c in d["por_cocina"]["peruana"]["candidatos"]]
    assert "Ají de gallina" in nombres, "si el catálogo cambia, este caso hay que rehacerlo"
    assert grafo.aviso_restricciones(d), "lista un plato con leche y no avisa"
