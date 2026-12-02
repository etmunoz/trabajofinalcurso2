# --8<-- encabezado-grupo
# Archivo: src/api/app.py
# Objetivo: Gateway FastAPI: unico punto de entrada a los agentes (API_KEY); ruta por turno, correo y aviso de cuota.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261117 1544
# Última modificación: 20261130
# --8<-- fin-encabezado-grupo

"""Gateway FastAPI (requisito duro §2): todo pasa por aquí; los agentes nunca se llaman directo.

Endpoints: GET /salud, GET /estado (clave Gemini), GET /agentes (protegido), POST /consulta (agente
principal `agente_catering`: router + worker; devuelve la ruta del turno y el `id_ejecucion`),
POST /aprobar (supervisor: decisión humana), GET /ejecuciones[/{id}] y GET /cotizaciones/{id}
(registro), GET /destinatarios y GET /correo (allowlist/estado), POST /enviar (correo). Todos los
protegidos exigen X-API-Key. Imports DIFERIDOS (el grafo requiere GOOGLE_API_KEY recién al invocar).
"""
from __future__ import annotations

from src.config import bootstrap  # noqa: F401  (ajustes web -> entorno; .env gana)

import os
import uuid

from fastapi import Depends, FastAPI, Header
from typing import Annotated

from pydantic import BaseModel, StringConstraints

from src.api.seguridad import verificar_api_key
from src.config import estado
from src.fichas import FICHAS

app = FastAPI(title="Gateway · Catering Sabores de Chile", version="0.3.0")


@app.middleware("http")
async def _log_acceso(request, call_next):
    """Registra cada llamada al gateway (sin guardar la clave) en la memoria."""
    resp = await call_next(request)
    try:
        from src.memoria import bd as memoria  # noqa: PLC0415
        memoria.registrar_acceso(request.url.path, request.method, resp.status_code,
                                 bool(request.headers.get("X-API-Key")))
    except Exception:  # noqa: BLE001
        pass
    return resp


class Consulta(BaseModel):
    pregunta: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]  # vacía -> 422
    sesion: str | None = None


class Correo(BaseModel):
    destinatario: str
    asunto: str
    mensaje: str
    pregunta: str | None = None
    agente: str | None = None
    ruta: list | None = None


@app.get("/salud")
def salud() -> dict:
    return {"estado": "ok"}


@app.get("/estado")
def estado_clave() -> dict:
    return {"gemini": estado.gemini()}


@app.get("/agentes", dependencies=[Depends(verificar_api_key)])
def agentes() -> dict:
    return {"agentes": [{"agente": g, "nombre": f["name"], "descripcion": f["description"]}
                        for g, f in FICHAS.items()]}


@app.get("/destinatarios", dependencies=[Depends(verificar_api_key)])
def destinatarios() -> dict:
    from src.memoria import bd as memoria  # noqa: PLC0415
    return {"destinatarios": [d["correo"] for d in memoria.listar_destinatarios(True)]}


@app.get("/correo", dependencies=[Depends(verificar_api_key)])
def correo_estado() -> dict:
    from src.memoria import bd as memoria  # noqa: PLC0415
    return {"configurado": bool(os.environ.get("SMTP_USER") and os.environ.get("SMTP_PASS")),
            "destinatarios": [d["correo"] for d in memoria.listar_destinatarios(True)]}


@app.post("/enviar", dependencies=[Depends(verificar_api_key)])
def enviar(c: Correo) -> dict:
    from src.canales import correo as cmod  # noqa: PLC0415
    return cmod.enviar(c.destinatario, c.asunto, c.pregunta or "", c.mensaje, c.ruta or [], c.agente)


class RegistroCorreo(BaseModel):
    correo: str


@app.get("/mi-correo", dependencies=[Depends(verificar_api_key)])
def mi_correo(x_usuario: str | None = Header(default=None, alias="X-Usuario")) -> dict:
    from src.memoria import bd as memoria  # noqa: PLC0415
    return {"usuario": x_usuario, "correo": memoria.correo_de_usuario(x_usuario or "")}


@app.post("/registrar-correo", dependencies=[Depends(verificar_api_key)])
def registrar_correo(c: RegistroCorreo, x_usuario: str | None = Header(default=None, alias="X-Usuario")) -> dict:
    from src.memoria import bd as memoria  # noqa: PLC0415
    correo = (c.correo or "").strip()
    if "@" not in correo or "." not in correo:
        return {"ok": False, "error": "correo inválido"}
    memoria.registrar_destinatario(correo, nombre=(x_usuario or ""))
    return {"ok": True, "correo": correo.lower()}


@app.post("/consulta", dependencies=[Depends(verificar_api_key)])
def consulta(c: Consulta, x_usuario: str | None = Header(default=None, alias="X-Usuario")) -> dict:
    """Objetivo: atender una solicitud con el agente principal `agente_catering` (router + worker).
    Entrada: {pregunta, sesion?} + X-Usuario (lo pone el BFF; el rol se lee del store, no del cliente).
    Salida: {sesion, respuesta, id_ejecucion, intencion, desenlace, ruta, elegido, motivo, origen}."""
    from langchain_core.messages import HumanMessage  # noqa: PLC0415

    from src.agente_catering import registro  # noqa: PLC0415
    from src.agente_catering.graph import obtener_grafo  # noqa: PLC0415
    from src.config import usuarios  # noqa: PLC0415
    from src.memoria import bd as memoria  # noqa: PLC0415

    sesion = c.sesion or uuid.uuid4().hex
    usuario = x_usuario or "anon"
    hilo = f"{usuario}:{sesion}"
    try:
        rol = usuarios.rol_de(x_usuario or "")
    except Exception:  # noqa: BLE001 - sin store de usuarios: mínimo privilegio
        rol = "vendedor"
    try:
        memoria.guardar_mensaje(hilo, "usuario", c.pregunta)
    except Exception:  # noqa: BLE001
        pass
    # El id se crea ACÁ, antes de invocar, y la fila de `ejecuciones` se abre en `en_curso`. Así:
    # (1) los pasos de la traza pueden colgarse de ella desde el primer nodo, y (2) si el grafo
    # lanza, hay una fila que decir dónde se cortó. Antes el id nacía en un nodo del final, así que
    # una excepción en medio no dejaba ningún rastro.
    idx = registro.nuevo_id_ejecucion()
    registro.abrir_ejecucion(idx, usuario, rol, hilo, c.pregunta)
    # Deja dicho de qué ejecución vienen las llamadas a terceros que se hagan de acá en adelante.
    # Va por ContextVar porque `fuentes.py`, `correo.py` y `rag.py` están a varias capas de aquí y
    # pasarles el id por parámetro obligaría a cambiar firmas en media aplicación por un dato de
    # diagnóstico.
    from src.observabilidad import traza as _tz  # noqa: PLC0415

    _tz.ejecucion_actual.set(idx)
    try:
        res = obtener_grafo().invoke(
            {"messages": [HumanMessage(content=c.pregunta)], "usuario": usuario, "rol": rol,
             "hilo": hilo, "id_ejecucion": idx},
            {"configurable": {"thread_id": hilo}, "recursion_limit": 40})
    except Exception as e:  # noqa: BLE001 - el grafo ya degrada internamente; esto es el último muro
        from src.observabilidad import traza  # noqa: PLC0415

        ultimo = next((p["nombre"] for p in reversed(traza.pasos_de(idx))), "")
        registro.marcar_error(idx, f"{type(e).__name__}: {e}", ultimo)
        traza.cerrar(idx)
        print(f"[gateway] error en agente_catering: {type(e).__name__}: {e}")
        return {"sesion": sesion, "error": "interno", "elegido": None, "motivo": None, "origen": "error",
                "ruta": [], "id_ejecucion": idx, "intencion": None, "desenlace": "error",
                "respuesta": "Ocurrió un error procesando la consulta. Intenta nuevamente. "
                             f"🧾 id de ejecución: {idx}"}
    from src.observabilidad import traza as _traza  # noqa: PLC0415

    _traza.cerrar(idx)   # el ciclo de vida de la ejecución termina acá, no dentro de un nodo
    if "respaldo" not in (res.get("modelo_usado") or "") and "ninguno" not in (res.get("modelo_usado") or ""):
        estado.set_gemini(True, "ok")
    respuesta = res.get("respuesta") or ""
    try:
        memoria.guardar_mensaje(hilo, "asistente", respuesta, agente="agente_catering")
    except Exception:  # noqa: BLE001
        pass
    return {"sesion": sesion, "respuesta": respuesta, "id_ejecucion": res.get("id_ejecucion"),
            "intencion": res.get("intencion"), "desenlace": res.get("desenlace"), "rol": rol,
            "modelo_usado": res.get("modelo_usado"), "elegido": "agente_catering", "motivo": res.get("motivo"),
            "origen": res.get("desenlace"), "ruta": res.get("ruta") or []}


class Aprobacion(BaseModel):
    id_cotizacion: int
    aprobado: bool


@app.post("/aprobar", dependencies=[Depends(verificar_api_key)])
def aprobar(a: Aprobacion, x_usuario: str | None = Header(default=None, alias="X-Usuario")) -> dict:
    """Objetivo: decisión humana sobre un pedido pendiente (reanuda el `interrupt()`). Exige API_KEY **y**
    que X-Usuario tenga rol supervisor; un vendedor recibe 403 y el pedido no cambia.
    Salida: {ok, estado} o HTTP 403."""
    from fastapi import HTTPException  # noqa: PLC0415

    from src.agente_catering import aprobacion  # noqa: PLC0415
    from src.config import usuarios  # noqa: PLC0415

    if usuarios.rol_de(x_usuario or "") != "supervisor":
        raise HTTPException(status_code=403, detail="solo un supervisor puede aprobar o rechazar pedidos")
    return aprobacion.resolver(a.id_cotizacion, a.aprobado, x_usuario or "")


def _rol(x_usuario: str | None) -> str:
    from src.config import usuarios  # noqa: PLC0415

    try:
        return usuarios.rol_de(x_usuario or "")
    except Exception:  # noqa: BLE001
        return "vendedor"


@app.get("/ejecuciones", dependencies=[Depends(verificar_api_key)])
def listar_ejecuciones(n: int = 20, x_usuario: str | None = Header(default=None, alias="X-Usuario")) -> dict:
    """Objetivo: últimas ejecuciones del agente principal (registro de la pauta); un vendedor ve solo las
    suyas. Salida: {ejecuciones}."""
    from src.agente_catering import registro  # noqa: PLC0415

    rol, filas = _rol(x_usuario), registro.ejecuciones(max(1, min(n, 200)))
    return {"ejecuciones": [f for f in filas if registro.puede_ver(f, x_usuario or "anon", rol)]}


@app.get("/ejecuciones/{id_ejecucion}", dependencies=[Depends(verificar_api_key)])
def ver_ejecucion(id_ejecucion: str, x_usuario: str | None = Header(default=None, alias="X-Usuario")) -> dict:
    """Objetivo: una ejecución por id (vincula la respuesta con el flujo que corrió). Solo el dueño o un
    supervisor (anti-IDOR). Salida: dict o 404."""
    from fastapi import HTTPException  # noqa: PLC0415

    from src.agente_catering import registro  # noqa: PLC0415

    e = registro.ejecucion(id_ejecucion)
    if not registro.puede_ver(e, x_usuario or "anon", _rol(x_usuario)):
        raise HTTPException(status_code=404, detail="ejecución no encontrada")
    return e


@app.get("/cotizaciones/{id_cotizacion}", dependencies=[Depends(verificar_api_key)])
def ver_cotizacion(id_cotizacion: int, x_usuario: str | None = Header(default=None, alias="X-Usuario")) -> dict:
    """Objetivo: estado de una cotización/pedido (evidencia "la tabla no cambió"). Solo el dueño o un
    supervisor (anti-IDOR). Salida: dict o 404."""
    from fastapi import HTTPException  # noqa: PLC0415

    from src.agente_catering import registro  # noqa: PLC0415

    c = registro.cotizacion(id_cotizacion)
    if not registro.puede_ver(c, x_usuario or "anon", _rol(x_usuario)):
        raise HTTPException(status_code=404, detail="cotización no encontrada")
    return {k: c[k] for k in ("id", "usuario", "total", "descuento", "estado", "motivo", "aprobado_por", "version", "ts")}
