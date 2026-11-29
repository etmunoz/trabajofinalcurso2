# --8<-- encabezado-grupo
# Archivo: tests/test_bd_catalogo.py
# Objetivo: Cubrir el CRUD del catálogo único (bd_catalogo) sobre el fallback InMem, sin red ni PostgreSQL.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261128
# Última modificación: 20261128
# --8<-- fin-encabezado-grupo
"""Pruebas del catálogo único `src/catalogo/bd_catalogo.py`.

Cubren las **capacidades públicas de escritura** que la app de administración expone a una persona
(`upsert_*`, `set_item`, `borrar_*`) y las lecturas que dependen de ellas. DoD de las reglas §6: cada
capacidad pública con al menos un test de éxito y, donde aplica, uno de error.

`tests/conftest.py` fuerza `PG_DSN=""` → todo corre sobre el **fallback InMem** (sqlite `:memory:`),
así que la suite no toca ningún PostgreSQL real.
"""
from __future__ import annotations

import pytest

from src.catalogo import bd_catalogo as cat

PREFIJO = "zz-prueba"  # nombres propios de la prueba, para no chocar con la semilla


@pytest.fixture
def ingrediente() -> str:
    """Objetivo: crear un ingrediente de prueba y limpiarlo al final. Salida: str — su nombre."""
    nombre = f"{PREFIJO}-ingrediente"
    cat.upsert_ingrediente(nombre, "kg", 1000, kcal=100, grupo="verdura", alergenos="")
    yield nombre
    cat.borrar_ingrediente(nombre)


@pytest.fixture
def receta(ingrediente: str) -> str:
    """Objetivo: crear una receta de prueba con un ítem y limpiarla al final. Salida: str — su nombre."""
    nombre = f"{PREFIJO}-receta"
    cat.upsert_receta(nombre, "chilena", "fondo", 4, descripcion="receta de prueba")
    cat.set_item(nombre, ingrediente, 2.0)
    yield nombre
    cat.borrar_receta(nombre)


# --- semilla y lecturas -------------------------------------------------------------------------
def test_semilla_tiene_las_tres_cocinas():
    """El catálogo se siembra solo y trae las tres cocinas del caso."""
    r = cat.resumen()
    assert r["recetas"] >= 40
    assert r["ingredientes"] >= 70
    assert set(r["por_cocina"]) == {"chilena", "peruana", "china"}


def test_listar_recetas_filtra_por_cocina():
    peruanas = cat.listar_recetas(cocina="peruana")
    assert peruanas, "debe haber recetas peruanas"
    assert {x["cocina"] for x in peruanas} == {"peruana"}


def test_resolver_nombre_sin_distinguir_mayusculas_ni_exacto():
    """Regresión: el match exacto hacía fallar 'pastel de choclo' en minúsculas (reglas §11.1)."""
    assert cat.ver_receta("pastel de choclo").get("nombre")
    assert cat.ver_receta("PASTEL DE CHOCLO").get("nombre")


def test_receta_inexistente_devuelve_nota():
    assert "nota" in cat.ver_receta(f"{PREFIJO}-no-existe")
    assert "nota" in cat.costear_receta(f"{PREFIJO}-no-existe")


# --- CRUD de ingredientes -----------------------------------------------------------------------
def test_upsert_ingrediente_crea_y_actualiza(ingrediente: str):
    por_nombre = {i["nombre"]: i for i in cat.listar_ingredientes()}
    assert por_nombre[ingrediente]["precio_clp"] == 1000

    assert cat.upsert_ingrediente(ingrediente, "kg", 2500, kcal=120, grupo="verdura", alergenos="soya")
    por_nombre = {i["nombre"]: i for i in cat.listar_ingredientes()}
    assert por_nombre[ingrediente]["precio_clp"] == 2500
    assert por_nombre[ingrediente]["alergenos"] == "soya"


def test_upsert_ingrediente_rechaza_datos_incompletos():
    assert cat.upsert_ingrediente("", "kg", 100) is False
    assert cat.upsert_ingrediente(f"{PREFIJO}-sin-unidad", "", 100) is False


def test_borrar_ingrediente_en_uso_se_niega(receta: str, ingrediente: str):
    """Integridad: un ingrediente usado por una receta no se puede borrar."""
    assert cat.borrar_ingrediente(ingrediente) is False
    assert ingrediente in {i["nombre"] for i in cat.listar_ingredientes()}


def test_borrar_ingrediente_libre_funciona():
    nombre = f"{PREFIJO}-libre"
    cat.upsert_ingrediente(nombre, "un", 50)
    assert cat.borrar_ingrediente(nombre) is True
    assert nombre not in {i["nombre"] for i in cat.listar_ingredientes()}
    assert cat.borrar_ingrediente(nombre) is False  # ya no está


# --- CRUD de recetas e ítems --------------------------------------------------------------------
def test_upsert_receta_crea_y_actualiza(receta: str):
    r = cat.ver_receta(receta)
    assert r["cocina"] == "chilena" and r["tipo"] == "fondo" and r["porciones_base"] == 4

    assert cat.upsert_receta(receta, "peruana", "entrada", 8, descripcion="cambiada")
    r = cat.ver_receta(receta)
    assert (r["cocina"], r["tipo"], r["porciones_base"]) == ("peruana", "entrada", 8)


def test_upsert_receta_rechaza_datos_incompletos():
    assert cat.upsert_receta("", "chilena", "fondo", 4) is False
    assert cat.upsert_receta(f"{PREFIJO}-x", "chilena", "fondo", 0) is False


def test_set_item_y_costeo_reflejan_la_edicion(receta: str, ingrediente: str):
    """El costeo sale del catálogo: editar cantidad o precio cambia el total (regla L5 del caso)."""
    antes = cat.costear_receta(receta, personas=4)["total_clp"]
    assert antes == 2000  # 2 kg × $1.000, porciones_base 4 == personas 4

    assert cat.set_item(receta, ingrediente, 3.0)
    assert cat.costear_receta(receta, personas=4)["total_clp"] == 3000

    cat.upsert_ingrediente(ingrediente, "kg", 2000, grupo="verdura")
    assert cat.costear_receta(receta, personas=4)["total_clp"] == 6000


def test_costeo_escala_por_personas(receta: str):
    base = cat.costear_receta(receta, personas=4)["total_clp"]
    doble = cat.costear_receta(receta, personas=8)["total_clp"]
    assert doble == base * 2


def test_alergenos_se_derivan_de_los_ingredientes(receta: str, ingrediente: str):
    assert cat.alergenos_de(receta) == []
    cat.upsert_ingrediente(ingrediente, "kg", 1000, grupo="verdura", alergenos="soya,gluten")
    assert cat.alergenos_de(receta) == ["gluten", "soya"]


def test_borrar_item(receta: str, ingrediente: str):
    assert cat.borrar_item(receta, ingrediente) is True
    assert cat.ver_receta(receta)["ingredientes"] == []
    assert cat.borrar_item(receta, ingrediente) is False  # ya no está


def test_borrar_receta_arrastra_sus_items(ingrediente: str):
    nombre = f"{PREFIJO}-efimera"
    cat.upsert_receta(nombre, "china", "entrada", 2)
    cat.set_item(nombre, ingrediente, 1.0)
    assert cat.borrar_receta(nombre) is True
    assert "nota" in cat.ver_receta(nombre)
    # al no quedar ítems, el ingrediente vuelve a ser borrable
    assert cat.borrar_ingrediente(ingrediente) is True
