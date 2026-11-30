# --8<-- encabezado-grupo
# Archivo: tools/cargar_catering.py
# Objetivo: Cargar las ampliaciones de datos del catering: grafo (GraphRAG, tabla propia) e índice RAG (Redis tfc2_catering_rag).
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261130
# Última modificación: 20261130
# --8<-- fin-encabezado-grupo
"""Uso (en la VPS, con /etc/tfc2.env cargado):

    uv run python -m tools.cargar_catering            # grafo + RAG
    uv run python -m tools.cargar_catering --solo-grafo

Solo toca lo propio: la tabla `grafo_aristas` de la base `tfc2` y el índice Redis `REDIS_INDEX`
(def. `tfc2_catering_rag`; nunca un FLUSH global). El RAG requiere GOOGLE_API_KEY (embeddings).
"""
from __future__ import annotations

import sys

from dotenv import load_dotenv


def main() -> None:
    """Objetivo: cargar grafo y (opcional) RAG e imprimir las cifras. Salida: códigos de salida 0/1."""
    load_dotenv()
    from src.agente_catering import grafo  # noqa: PLC0415

    print(f"grafo: {grafo.cargar()} aristas en grafo_aristas")
    if "--solo-grafo" in sys.argv:
        return
    from src import rag  # noqa: PLC0415
    from src.rag import rag as modulo  # noqa: PLC0415

    print(f"rag: {rag.cargar()} fragmentos (backend {modulo.BACKEND}, índice {modulo.REDIS_INDEX}, "
          f"docs {modulo.CARPETA_DOCS})")


if __name__ == "__main__":
    main()
