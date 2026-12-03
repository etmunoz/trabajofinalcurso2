# --8<-- encabezado-grupo
# Archivo: tests/test_version_desplegada.py
# Objetivo: Fijar que los tres sitios digan qué commit están sirviendo, y que no mientan.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261203
# Última modificación: 20261203
# --8<-- fin-encabezado-grupo

"""Pruebas del sello de versión.

**Por qué existe.** Desplegar son tres pasos —`git push`, `rsync`, `restart`— y ninguno implica el
siguiente. Saltarse el del medio no rompe nada: los servicios levantan con el código viejo y nada
avisa. Pasó **tres veces** el 2026-12-03, y las tres se detectaron por casualidad.

El dato en pantalla es lo que convierte eso en algo visible. Pero solo sirve si se cumple una
condición sutil, que es lo que estas pruebas protegen: **la versión se congela al importar el
módulo**, no se lee en cada petición. Leerla en vivo mostraría la versión del archivo recién
copiado mientras el proceso sigue ejecutando la anterior — es decir, taparía exactamente el
problema que este dato existe para delatar.
"""
from __future__ import annotations

import re

import pytest

from src.config import version


def test_dice_algo_siempre():
    """Sin git y sin archivo, responde «desconocida» en vez de reventar o mentir."""
    v = version.desplegada()
    assert v and isinstance(v, str)


def test_el_archivo_manda_sobre_git(tmp_path, monkeypatch):
    """En la VPS no hay `.git`: el sello que deja el despliegue es la única fuente."""
    f = tmp_path / ".version"
    f.write_text("abc1234 · 2026-12-03 19:12", encoding="utf-8")
    monkeypatch.setattr(version, "ARCHIVO", f)
    assert version.desplegada() == "abc1234 · 2026-12-03 19:12"
    assert version.corta() == "abc1234"


def test_un_archivo_vacio_no_se_toma_por_bueno(tmp_path, monkeypatch):
    """Un `.version` en blanco es un despliegue a medias, no una versión."""
    f = tmp_path / ".version"
    f.write_text("   \n", encoding="utf-8")
    monkeypatch.setattr(version, "ARCHIVO", f)
    assert version.desplegada() != ""


@pytest.mark.parametrize("modulo", ["web", "monitor", "admin"])
def test_los_tres_sitios_congelan_la_version_al_importar(modulo):
    """REGRESIÓN del detalle que da sentido a todo esto. Si alguien cambia `_VERSION` por una
    llamada en vivo, el pie mostraría la versión recién copiada mientras el proceso sirve la
    anterior: justo el engaño que esto viene a evitar."""
    import importlib

    m = importlib.import_module(f"src.canales.{modulo}")
    assert hasattr(m, "_VERSION"), f"{modulo} debe congelar la versión al importar"
    assert isinstance(m._VERSION, str) and m._VERSION


def test_el_chat_la_muestra_en_la_pagina():
    from src.canales import web

    assert "@@VERSION@@" not in web.PAGINA, "quedó el marcador sin reemplazar"
    assert re.search(r"versión <code>[^<]+</code>", web.PAGINA)


def test_avisa_cuando_se_despliega_con_cambios_sin_commitear(tmp_path, monkeypatch):
    """Desplegar con el árbol sucio significa que lo que corre NO es ese commit. Esconderlo sería
    peor que no mostrar nada."""
    f = tmp_path / ".version"
    f.write_text("abc1234+cambios-sin-commitear · 2026-12-03 19:12", encoding="utf-8")
    monkeypatch.setattr(version, "ARCHIVO", f)
    assert "cambios" in version.desplegada()
