# --8<-- encabezado-grupo
# Archivo: src/agente_catering/evaluacion.py
# Objetivo: Ejecutar el conjunto versionado evals/casos_catering.jsonl (offline con pronósticos fijos, o contra el servicio desplegado).
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261130
# Última modificación: 20261130
# --8<-- fin-encabezado-grupo
"""Evaluación (ampliación +0,5): cada caso declara entrada, intención, desenlace y reglas climáticas esperadas.

- **offline** (`ejecutar_offline`): el grafo real con un modelo que responde de inmediato (P1) → todo lo
  demás es la ruta determinista; el clima se inyecta desde `evals/pronosticos/*.json` (reproducible).
  Mide el router de respaldo, límites, reglas C1–C8, permisos y desenlaces.
- **vivo** (`ejecutar_vivo`): POST al gateway desplegado con el LLM real; compara intención y desenlace
  (el clima real cambia, así que las reglas no se comparan).
"""
from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
CASOS = RAIZ / "evals" / "casos_catering.jsonl"
PRONOSTICOS = RAIZ / "evals" / "pronosticos"
SETUP = "Cotiza un almuerzo para 80 personas el {F3} en Pirque, al aire libre, de día. Lomo saltado y arroz chaufa."


def cargar_casos() -> list[dict]:
    """Objetivo: leer los casos versionados. Salida: list[dict]."""
    return [json.loads(l) for l in CASOS.read_text(encoding="utf-8").splitlines() if l.strip()]


def _fechas(texto: str, hoy: date) -> str:
    return texto.replace("{F3}", (hoy + timedelta(days=3)).strftime("%d/%m/%Y")) \
                .replace("{F20}", (hoy + timedelta(days=20)).strftime("%d/%m/%Y"))


def ejecutar_offline() -> list[dict]:
    """Objetivo: correr todos los casos sin red. Salida: [{id, ok, esperado, obtenido}]."""
    from langchain_core.messages import AIMessage, HumanMessage  # noqa: PLC0415
    from langchain_core.runnables import RunnableLambda  # noqa: PLC0415
    from langgraph.checkpoint.memory import InMemorySaver  # noqa: PLC0415

    from src.agente_catering import clima, registro  # noqa: PLC0415
    from src.agente_catering import graph as G  # noqa: PLC0415

    class _Inmediato:
        """Modelo de evaluación: responde sin herramientas (parada P1); sin salida estructurada (router de respaldo)."""

        def bind_tools(self, _t):
            return RunnableLambda(lambda _m: AIMessage("Listo."))

        def with_structured_output(self, _s):
            raise NotImplementedError

    hoy = date.today()
    # Se fijan TODAS las rutas por las que puede llegar el clima. Si alguna quedara sin fijar, el
    # eval saldría a la red y dejaría de ser reproducible: pasó al agregar el MCP propio (ADR-0002),
    # que introdujo dos caminos nuevos y el CI lo detectó con un C2 real donde se esperaba C8.
    orig = (clima._a2a, clima._replica_local, clima._mcp_mendoza,
            clima._mcp_propio, clima._respaldo_openmeteo)
    actual: dict = {"p": "favorable"}

    def _pron():
        if actual["p"] == "CAIDO":
            raise TimeoutError("especialista caído (simulado)")
        d = json.loads((PRONOSTICOS / f"{actual['p']}.json").read_text(encoding="utf-8"))
        return {**d, "fecha": (hoy + timedelta(days=3)).isoformat()}

    clima._a2a = lambda _c, _e: json.dumps(_pron())
    clima._replica_local = lambda _c, _f: None
    clima._mcp_mendoza = lambda _f: (_pron(), "MCP simulado (pronóstico fijo)")
    clima._mcp_propio = lambda _c, _f: (_pron(), "MCP propio simulado (pronóstico fijo)")
    clima._respaldo_openmeteo = lambda _c, _f: _pron()
    g = G.construir(lambda: (_Inmediato(), _Inmediato()), InMemorySaver())
    out = []
    try:
        for c in cargar_casos():
            hilo = f"eval-{c['id']}"
            cfg = {"configurable": {"thread_id": hilo}}
            base = {"usuario": "eval", "rol": c.get("rol", "vendedor"), "hilo": hilo}
            texto = _fechas(c["entrada"], hoy)
            if c.get("requiere_cotizacion"):
                actual["p"] = "favorable"
                r0 = g.invoke({**base, "messages": [HumanMessage(_fechas(SETUP, hoy))], "rol": "vendedor"}, cfg)
                texto = texto.replace("{ID}", str(r0["cotizacion"]["id"]))
            actual["p"] = c.get("pronostico") or "favorable"
            r = g.invoke({**base, "messages": [HumanMessage(texto)]}, cfg)
            ej = registro.ejecucion(r["id_ejecucion"]) or {}
            obtenido = {"intencion": r.get("intencion"), "desenlace": r.get("desenlace"),
                        "reglas": ej.get("reglas_clima", []), "delegaciones": ej.get("delegaciones", [])}
            ok = obtenido["intencion"] == c["intencion"] and obtenido["desenlace"] == c["desenlace"]
            if "reglas" in c:
                ok = ok and sorted(obtenido["reglas"]) == sorted(c["reglas"])
            if c.get("delegacion"):
                ok = ok and any(str(d).startswith(c["delegacion"]) for d in obtenido["delegaciones"])
            if c.get("sin_clima"):
                ok = ok and not obtenido["delegaciones"]
            if c.get("quitado"):
                ok = ok and c["quitado"] not in r["respuesta"].split("Versión original")[0]
            out.append({"id": c["id"], "ok": ok, "esperado": {k: c.get(k) for k in ("intencion", "desenlace", "reglas")},
                        "obtenido": obtenido})
    finally:
        (clima._a2a, clima._replica_local, clima._mcp_mendoza,
         clima._mcp_propio, clima._respaldo_openmeteo) = orig
    return out


def ejecutar_vivo(url: str, api_key: str, usuario: str = "") -> list[dict]:
    """Objetivo: correr los casos contra el gateway desplegado (LLM real). Entrada: url base del gateway,
    api_key, usuario (X-Usuario; su rol define vendedor/supervisor). Salida: [{id, ok, ..., id_ejecucion}].
    Omite E7 (requiere provocar la caída) y E9d (requiere un usuario supervisor)."""
    import urllib.request  # noqa: PLC0415
    import uuid  # noqa: PLC0415

    def post(texto, sesion):
        req = urllib.request.Request(f"{url.rstrip('/')}/consulta", method="POST",
                                     data=json.dumps({"pregunta": texto, "sesion": sesion}).encode(),
                                     headers={"Content-Type": "application/json", "X-API-Key": api_key,
                                              "X-Usuario": usuario})
        with urllib.request.urlopen(req, timeout=180) as r:
            return json.loads(r.read().decode())

    hoy, out = date.today(), []
    for c in cargar_casos():
        if c["id"] in ("E7", "E9d"):
            continue
        sesion = f"eval-{c['id']}-{uuid.uuid4().hex[:6]}"
        texto = _fechas(c["entrada"], hoy)
        try:
            if c.get("requiere_cotizacion"):
                r0 = post(_fechas(SETUP, hoy), sesion)
                idc = next((t for t in r0.get("respuesta", "").split() if t.isdigit()), "0")
                texto = texto.replace("{ID}", idc)
            r = post(texto, sesion)
            ok = r.get("intencion") == c["intencion"] and r.get("desenlace") in (c["desenlace"], "fallback" if c["desenlace"] == "ok" else c["desenlace"])
            out.append({"id": c["id"], "ok": ok, "esperado": {"intencion": c["intencion"], "desenlace": c["desenlace"]},
                        "obtenido": {"intencion": r.get("intencion"), "desenlace": r.get("desenlace")},
                        "id_ejecucion": r.get("id_ejecucion"), "modelo": r.get("modelo_usado")})
        except Exception as e:  # noqa: BLE001
            out.append({"id": c["id"], "ok": False, "error": f"{type(e).__name__}: {e}"})
    return out
