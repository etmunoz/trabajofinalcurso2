# --8<-- encabezado-grupo
# Archivo: src/memoria/checkpointer.py
# Objetivo: Checkpointer compartido de los grafos de la capa FastAPI: PostgresSaver (durable) con InMemorySaver de respaldo.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261130
# Última modificación: 20261130
# --8<-- fin-encabezado-grupo
"""Memoria de corto plazo de los hilos (ADR-0001), extraída del coordinador para reutilizarla en
`agente_catering` (ReAct durable, `interrupt()` y memoria persistente)."""
from __future__ import annotations

import os

from langgraph.checkpoint.memory import InMemorySaver


def crear_checkpointer(quien: str = "grafo"):
    """Objetivo: elegir el checkpointer. Con `PG_DSN` y Postgres alcanzable usa **PostgresSaver** (sobrevive
    reinicios); si no, `InMemorySaver` para NO tumbar el gateway. Entrada: quien (etiqueta de log).
    Salida: (checkpointer, etiqueta 'postgres'|'memoria')."""
    dsn = os.environ.get("PG_DSN", "").strip()
    if not dsn:
        return InMemorySaver(), "memoria"
    try:
        from psycopg_pool import ConnectionPool  # noqa: PLC0415
        from langgraph.checkpoint.postgres import PostgresSaver  # noqa: PLC0415

        # timeout=5: con un PG_DSN malo el fallback ocurre rápido y el arranque no se cuelga.
        pool = ConnectionPool(conninfo=dsn, max_size=10, open=True, timeout=5,
                              kwargs={"autocommit": True, "prepare_threshold": 0})
        cp = PostgresSaver(pool)
        cp.setup()  # crea/migra las tablas del checkpointer (idempotente)
        return cp, "postgres"
    except Exception as e:  # noqa: BLE001 - si Postgres no está, el gateway sigue con memoria volátil
        print(f"[{quien}] PG_DSN presente pero PostgresSaver no disponible ({type(e).__name__}): uso InMemorySaver.")
        return InMemorySaver(), "memoria"
