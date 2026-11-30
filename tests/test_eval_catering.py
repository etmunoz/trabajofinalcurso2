# --8<-- encabezado-grupo
# Archivo: tests/test_eval_catering.py
# Objetivo: Ejecutar el conjunto versionado de casos (evals/casos_catering.jsonl) offline y exigir 100 % de aciertos.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261130
# Última modificación: 20261130
# --8<-- fin-encabezado-grupo
"""Ampliación "Evaluación": casos versionados con resultados esperados, ejecutados en cada `pytest`."""
from src.agente_catering import evaluacion


def test_conjunto_versionado_tiene_los_12_escenarios():
    ids = {c["id"][:3].rstrip("abcd") for c in evaluacion.cargar_casos()}
    assert {f"E{i}" for i in range(1, 13)} <= ids and len(evaluacion.cargar_casos()) >= 25


def test_eval_offline_todos_los_casos_pasan():
    res = evaluacion.ejecutar_offline()
    fallidos = [r for r in res if not r["ok"]]
    assert not fallidos, fallidos
