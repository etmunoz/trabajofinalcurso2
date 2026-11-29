# --8<-- encabezado-grupo
# Archivo: tests/conftest.py
# Objetivo: Hacer la suite hermética: fuerza el fallback InMem (sin PostgreSQL) y stores SQLite temporales.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261128 1655
# Última modificación: 20261128
# --8<-- fin-encabezado-grupo
"""Config global de pytest.

`PG_DSN=""` fuerza el **fallback InMem** de `src/memoria/bd.py` y de los stores migrados: la suite
NUNCA se conecta a un PostgreSQL real (hermética y reproducible, aunque la máquina tenga `PG_DSN`).
"""
import os

os.environ["PG_DSN"] = ""
