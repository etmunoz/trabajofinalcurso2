# --8<-- encabezado-grupo
# Archivo: src/agente_catering/aprobacion.py
# Objetivo: Aprobación humana de pedidos (L7/L8) con interrupt(): el supervisor aprueba o rechaza y eso cambia el resultado.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261130
# Última modificación: 20261130
# --8<-- fin-encabezado-grupo
"""Control avanzado (ampliación +0,5): un grafo mínimo por pedido, hilo `aprobacion-<id>`, que se detiene
en `interrupt()` hasta que un supervisor decide desde el monitor (gateway `POST /aprobar`). Va en un hilo
aparte para no bloquear la conversación del vendedor. El checkpointer es el compartido (PostgresSaver →
la espera sobrevive a un reinicio)."""
from __future__ import annotations

from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from src.agente_catering import registro


class EstadoAprobacion(TypedDict, total=False):
    """Objetivo: estado del pedido en espera. Campos: id, motivo, descuento, vendedor, decision."""

    id: int
    motivo: str
    descuento: float
    vendedor: str
    decision: dict


def _esperar(e: EstadoAprobacion) -> dict:
    """Nodo: se detiene aquí (interrupt) hasta recibir {aprobado: bool, supervisor: str}."""
    return {"decision": interrupt({"id": e["id"], "motivo": e["motivo"], "descuento": e["descuento"]})}


def _aplicar(e: EstadoAprobacion) -> dict:
    """Nodo: aplica la decisión humana al pedido."""
    aplicar_decision(e["id"], bool(e["decision"].get("aprobado")), e["decision"].get("supervisor", "supervisor"))
    return {}


def aplicar_decision(idc: int, aprobado: bool, supervisor: str) -> None:
    """Objetivo: confirmar (aprobado) o rechazar (se mantiene sin descuento) un pedido pendiente."""
    if aprobado:
        registro.cambiar_estado(idc, "confirmado", f"aprobado por {supervisor}", aprobado_por=supervisor)
    else:
        registro.cambiar_estado(idc, "rechazado", f"rechazado por {supervisor}: se mantiene sin descuento",
                                descuento=0, aprobado_por=supervisor)


_G = None


def _grafo():
    global _G  # noqa: PLW0603
    if _G is None:
        from src.agente_catering.graph import obtener_checkpointer  # noqa: PLC0415

        g = StateGraph(EstadoAprobacion)
        g.add_node("esperar", _esperar)
        g.add_node("aplicar", _aplicar)
        g.add_edge(START, "esperar")
        g.add_edge("esperar", "aplicar")
        g.add_edge("aplicar", END)
        _G = g.compile(checkpointer=obtener_checkpointer())
    return _G


def _cfg(idc: int) -> dict:
    return {"configurable": {"thread_id": f"aprobacion-{idc}"}}


def solicitar(idc: int, motivo: str, descuento: float, vendedor: str) -> None:
    """Objetivo: dejar el pedido esperando la decisión humana (corre hasta el interrupt)."""
    _grafo().invoke({"id": idc, "motivo": motivo, "descuento": descuento, "vendedor": vendedor}, _cfg(idc))


def resolver(idc: int, aprobado: bool, supervisor: str) -> dict:
    """Objetivo: reanudar el hilo con la decisión del supervisor. Entrada: id, aprobado, supervisor.
    Salida: {ok, estado|error}. Si el hilo se perdió (InMem tras reinicio) aplica la decisión directo."""
    cot = registro.cotizacion(idc)
    if not cot or cot["estado"] != "pendiente_aprobacion":
        return {"ok": False, "error": f"la cotización {idc} no está pendiente de aprobación"}
    g = _grafo()
    if g.get_state(_cfg(idc)).next:
        g.invoke(Command(resume={"aprobado": aprobado, "supervisor": supervisor}), _cfg(idc))
    else:
        aplicar_decision(idc, aprobado, supervisor)
    return {"ok": True, "estado": registro.cotizacion(idc)["estado"]}
