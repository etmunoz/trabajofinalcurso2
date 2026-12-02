# --8<-- encabezado-grupo
# Archivo: tests/test_texto_hablado.py
# Objetivo: Fijar qué se muestra y qué se dice en el canal de voz, ejecutando el JavaScript real.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261202
# Última modificación: 20261202
# --8<-- fin-encabezado-grupo

"""Pruebas de `aTextoPlano()` y `paraVoz()`, las dos funciones del navegador.

**Por qué se ejecuta JavaScript de verdad.** El arreglo vive en el cliente, no en Python. Una
prueba que solo mirara que el texto del archivo contiene «paraVoz» no probaría nada: el defecto que
origina este archivo era precisamente que la función no existía y nadie lo notó hasta ver una
grabación. Así que se extrae el bloque compartido de `web.py`, se corre con **node** y se comparan
las salidas. Si no hay node, la prueba se salta en vez de mentir.

Los casos salen de las grabaciones del canal de voz (`evidencias/0039-canal-de-voz`): son el texto
literal que el sistema mostró y que el sintetizador leyó mal.
"""
from __future__ import annotations

import json
import shutil
import subprocess

import pytest

from src.canales.web import JS_TEXTO_HABLADO

node = pytest.mark.skipif(shutil.which("node") is None, reason="node no está instalado")


def correr(funcion: str, entrada: str) -> str:
    """Objetivo: evaluar una de las dos funciones del navegador con node.
    Entradas: funcion ('aTextoPlano' | 'paraVoz'), entrada (str) — el texto de la respuesta.
    Salida: str — lo que devuelve la función. Errores: propaga si node falla."""
    guion = JS_TEXTO_HABLADO + (
        f"\nprocess.stdout.write({funcion}(JSON.parse(process.argv[1])));\n")
    r = subprocess.run(["node", "-e", guion, json.dumps(entrada)],
                       capture_output=True, text=True, check=True)
    return r.stdout


# Lo que de verdad mostró el sistema en Prueba_02, con el Markdown intacto.
RECETA = ("Aquí tienes la receta del **Pollo con verduras al wok**:\n"
          "\n"
          "- **Cocina:** China\n"
          "- **Tipo:** Fondo\n"
          "\n"
          "### Ingredientes (para las 4 porciones base)\n"
          "* **Pechuga de pollo:** 500 g\n"
          "\n"
          "*(FUENTE: china-pollo-con-verduras-al-wok.md)*\n"
          "\n"
          "🧾 id de ejecución: 20261202-001925-e4999188f96b")


@node
@pytest.mark.parametrize(("crudo", "esperado"), [
    ("**Pollo con verduras al wok**", "Pollo con verduras al wok"),
    ("- **Cocina:** China", "· Cocina: China"),
    ("* **Pechuga de pollo:** 500 g", "· Pechuga de pollo: 500 g"),
    ("### Ingredientes (para las 4 porciones base)", "Ingredientes (para las 4 porciones base)"),
    ("*(FUENTE: china-pollo-con-verduras-al-wok.md)*", "(FUENTE: china-pollo-con-verduras-al-wok.md)"),
    ("usa `tamari` en vez de soya", "usa tamari en vez de soya"),
    ("ver [la receta](https://x/y)", "ver la receta"),
])
def test_el_markdown_no_se_muestra_crudo(crudo, esperado):
    """La página de voz escribe en texto plano: sin esto el docente lee «**Cocina:**» tal cual."""
    assert correr("aTextoPlano", crudo) == esperado


@node
def test_lo_que_se_muestra_conserva_el_id_y_el_signo_peso():
    """En pantalla el id sirve para trazabilidad y «$» es lo correcto en Chile: ahí no se tocan.
    La diferencia es solo con lo que se dice."""
    salida = correr("aTextoPlano", RECETA)
    assert "🧾 id de ejecución: 20261202-001925-e4999188f96b" in salida
    assert "**" not in salida and "###" not in salida


@node
def test_no_se_dice_el_id_de_ejecucion():
    """REGRESIÓN. En Prueba_04 el sintetizador recitó el id dígito por dígito: once segundos de
    hexadecimal al final de la cotización."""
    assert "🧾" not in correr("paraVoz", RECETA)
    assert "e4999188f96b" not in correr("paraVoz", RECETA)


@node
@pytest.mark.parametrize(("crudo", "esperado"), [
    ("TOTAL $1.213.900", "TOTAL 1.213.900 pesos"),
    ("por persona $12.139", "por persona 12.139 pesos"),
    ("· toldo × 100 — $250.000, C3", "toldo × 100 — 250.000 pesos, C3"),
])
def test_los_montos_se_dicen_en_pesos_no_en_dolares(crudo, esperado):
    """REGRESIÓN. La voz es-CL pronuncia «$» como «dólares»: en Prueba_04 el total se escuchó como
    «un millón doscientos trece mil novecientos dólares». Es una cotización chilena."""
    assert correr("paraVoz", crudo).strip() == esperado


@node
def test_el_separador_no_se_lee_como_punto_centrado():
    """El «·» que usa la cotización lo pronuncia «punto centrado», ocho veces en Prueba_04."""
    assert correr("paraVoz", "Evento: 2026-12-03 · Pirque · 100 personas") == (
        "Evento: 2026-12-03, Pirque, 100 personas")


@node
def test_una_respuesta_vacia_no_rompe_nada():
    """El canal responde «(sin respuesta)» cuando algo falla; no puede caerse al hablar."""
    assert correr("paraVoz", "") == ""
    assert correr("aTextoPlano", "") == ""
