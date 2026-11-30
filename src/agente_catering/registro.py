# --8<-- encabezado-grupo
# Archivo: src/agente_catering/registro.py
# Objetivo: Persistencia del catering (PostgreSQL + InMem): cotizaciones/pedidos y registro `ejecuciones` de cada flujo.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261130
# Última modificación: 20261130
# --8<-- fin-encabezado-grupo
"""Tablas `cotizaciones` (borrador → pendiente_aprobacion → confirmado/rechazado) y `ejecuciones`
(qué flujo corrió y cómo terminó: pauta, criterio Despliegue). Usa `src/config/almacen.conn`
(PostgreSQL con `PG_DSN`, InMem si no). Los campos lista/dict se guardan como JSON en TEXT.
"""
from __future__ import annotations

import json
from datetime import datetime
from zoneinfo import ZoneInfo

from src.config import almacen

DDL = [
    "CREATE TABLE IF NOT EXISTS cotizaciones (id INTEGER PRIMARY KEY, hilo TEXT, usuario TEXT, "
    "datos TEXT, total INTEGER, descuento REAL DEFAULT 0, estado TEXT, motivo TEXT, aprobado_por TEXT, "
    "version INTEGER DEFAULT 1, ts TEXT)",
    "CREATE TABLE IF NOT EXISTS ejecuciones (id TEXT PRIMARY KEY, ts TEXT, usuario TEXT, rol TEXT, "
    "hilo TEXT, intencion TEXT, ruta TEXT, herramientas TEXT, delegaciones TEXT, reglas_clima TEXT, "
    "modelo_usado TEXT, desenlace TEXT, duracion_ms INTEGER, pregunta TEXT)",
]
_FIRMA = "catering_v1"


def _ahora() -> str:
    return datetime.now(ZoneInfo("America/Santiago")).isoformat(timespec="seconds")


def _db():
    return almacen.conn(DDL, _FIRMA)


def nuevo_id_ejecucion() -> str:
    """Objetivo: id legible y único de ejecución ('AAAAMMDD-HHMMSS-xxxx'). Salida: str."""
    import uuid  # noqa: PLC0415

    return datetime.now(ZoneInfo("America/Santiago")).strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:12]


def registrar_ejecucion(fila: dict) -> str:
    """Objetivo: guardar una ejecución. Entrada: dict con las columnas de `ejecuciones` (listas como
    listas). Salida: el id. No lanza: si la BD falla, el flujo igual responde (se pierde solo el registro)."""
    f = {k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v) for k, v in fila.items()}
    f.setdefault("ts", _ahora())
    cols = ["id", "ts", "usuario", "rol", "hilo", "intencion", "ruta", "herramientas", "delegaciones",
            "reglas_clima", "modelo_usado", "desenlace", "duracion_ms", "pregunta"]
    try:
        with _db() as db:
            db.execute(f"INSERT INTO ejecuciones ({','.join(cols)}) VALUES ({','.join(['%s'] * len(cols))})",
                       tuple(f.get(c) for c in cols))
    except Exception as e:  # noqa: BLE001
        print(f"[catering] no se pudo registrar la ejecución ({type(e).__name__})")
    return f["id"]


def _decod(fila: dict, campos: tuple[str, ...]) -> dict:
    d = dict(fila)
    for c in campos:
        try:
            d[c] = json.loads(d[c]) if d.get(c) else []
        except (TypeError, json.JSONDecodeError):
            pass
    return d


def ejecucion(id_: str) -> dict | None:
    """Objetivo: una ejecución por id (para vincular respuesta ↔ registro). Salida: dict o None."""
    with _db() as db:
        r = db.execute("SELECT * FROM ejecuciones WHERE id=%s", (id_,)).fetchone()
    return _decod(r, ("ruta", "herramientas", "delegaciones", "reglas_clima")) if r else None


def ejecuciones(n: int = 40) -> list[dict]:
    """Objetivo: últimas `n` ejecuciones (monitor). Salida: list[dict] (listas como texto legible)."""
    with _db() as db:
        filas = db.execute("SELECT * FROM ejecuciones ORDER BY ts DESC, id DESC LIMIT %s", (n,)).fetchall()
    out = []
    for f in filas:
        d = _decod(f, ("ruta", "herramientas", "delegaciones", "reglas_clima"))
        for c in ("ruta", "herramientas", "delegaciones", "reglas_clima"):
            if isinstance(d.get(c), list):
                d[c] = " → ".join(map(str, d[c])) if c == "ruta" else ", ".join(map(str, d[c]))
        out.append(d)
    return out


def guardar_cotizacion(hilo: str, usuario: str, datos: dict, total: int, id_: int | None = None) -> int:
    """Objetivo: crear (id None) o versionar (id dado) una cotización en borrador.
    Entrada: hilo, usuario, datos (dict completo), total CLP. Salida: id de la cotización."""
    with _db() as db:
        if id_ is not None and db.execute("SELECT id FROM cotizaciones WHERE id=%s", (id_,)).fetchone():
            db.execute("UPDATE cotizaciones SET datos=%s, total=%s, estado='borrador', version=version+1, ts=%s "
                       "WHERE id=%s", (json.dumps(datos, ensure_ascii=False), total, _ahora(), id_))
            return id_
        r = db.execute("SELECT COALESCE(MAX(id), 0) + 1 AS n FROM cotizaciones").fetchone()
        nuevo = int(r["n"])
        db.execute("INSERT INTO cotizaciones (id, hilo, usuario, datos, total, estado, ts) "
                   "VALUES (%s,%s,%s,%s,%s,'borrador',%s)",
                   (nuevo, hilo, usuario, json.dumps(datos, ensure_ascii=False), total, _ahora()))
        return nuevo


def puede_ver(fila: dict | None, usuario: str, rol: str) -> bool:
    """Objetivo: control de pertenencia (anti-IDOR): un vendedor solo ve/actúa sobre SUS cotizaciones y
    ejecuciones; un supervisor, sobre todas. Entrada: fila (con 'usuario'), usuario, rol. Salida: bool."""
    return bool(fila) and (rol == "supervisor" or fila.get("usuario") == usuario)


def cotizacion(id_: int) -> dict | None:
    """Objetivo: leer una cotización. Salida: dict con `datos` decodificado, o None."""
    with _db() as db:
        r = db.execute("SELECT * FROM cotizaciones WHERE id=%s", (id_,)).fetchone()
    if not r:
        return None
    d = dict(r)
    d["datos"] = json.loads(d["datos"] or "{}")
    return d


def cambiar_estado(id_: int, estado: str, motivo: str = "", descuento: float | None = None,
                   aprobado_por: str | None = None) -> None:
    """Objetivo: transición de estado de una cotización (solo la llama el flujo de pedido o la aprobación)."""
    with _db() as db:
        db.execute("UPDATE cotizaciones SET estado=%s, motivo=%s, descuento=COALESCE(%s, descuento), "
                   "aprobado_por=COALESCE(%s, aprobado_por), ts=%s WHERE id=%s",
                   (estado, motivo, descuento, aprobado_por, _ahora(), id_))


def cotizaciones(estado: str | None = None, n: int = 40) -> list[dict]:
    """Objetivo: listar cotizaciones (monitor), opcionalmente por estado. Salida: list[dict] sin `datos`."""
    with _db() as db:
        if estado:
            filas = db.execute("SELECT id, usuario, total, descuento, estado, motivo, aprobado_por, version, ts "
                               "FROM cotizaciones WHERE estado=%s ORDER BY id DESC LIMIT %s", (estado, n)).fetchall()
        else:
            filas = db.execute("SELECT id, usuario, total, descuento, estado, motivo, aprobado_por, version, ts "
                               "FROM cotizaciones ORDER BY id DESC LIMIT %s", (n,)).fetchall()
    return [dict(f) for f in filas]
