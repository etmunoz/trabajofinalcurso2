# --8<-- encabezado-grupo
# Archivo: src/config/estado.py
# Objetivo: Estado runtime de la clave Gemini (cuota/tokens) en PostgreSQL+InMem, para avisar por la web.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261117 1850
# Última modificación: 20261128
# --8<-- fin-encabezado-grupo

"""Estado runtime de la clave Gemini: OK o 'cuota/tokens agotados', con marca de tiempo.

Lo escribe el gateway al invocar a los agentes; lo lee el monitor/web para avisar. **Persistencia:
PostgreSQL primario + InMem fallback** (ver src/config/almacen.py). `es_cuota(texto)` clasifica el error.
"""
from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from src.config import almacen

_TZ = ZoneInfo("America/Santiago")
DDL = ["CREATE TABLE IF NOT EXISTS estado (clave TEXT PRIMARY KEY, ok INTEGER, detalle TEXT, ts TEXT)"]
_PATRONES = ("quota", "resource_exhausted", "resourceexhausted", "429", "rate limit",
             "exceeded", "insufficient", "sin cuota")


def es_cuota(texto: str) -> bool:
    """Objetivo: True si el texto de error parece de cuota/tokens agotados."""
    t = (texto or "").lower()
    return any(p in t for p in _PATRONES)


def set_gemini(ok: bool, detalle: str = "") -> None:
    """Objetivo: registrar el estado de la clave Gemini."""
    with almacen.conn(DDL, "estado") as db:
        db.execute("INSERT INTO estado (clave, ok, detalle, ts) VALUES ('gemini',%s,%s,%s) "
                   "ON CONFLICT (clave) DO UPDATE SET ok=excluded.ok, detalle=excluded.detalle, ts=excluded.ts",
                   (1 if ok else 0, detalle, datetime.now(_TZ).isoformat(timespec="seconds")))


def gemini() -> dict:
    """Objetivo: estado actual de la clave Gemini. Salida: {ok, detalle, ts} (ok None si nunca se usó)."""
    with almacen.conn(DDL, "estado") as db:
        r = db.execute("SELECT ok, detalle, ts FROM estado WHERE clave='gemini'").fetchone()
    if not r:
        return {"ok": None, "detalle": "sin uso aún", "ts": None}
    return {"ok": bool(r["ok"]), "detalle": r["detalle"], "ts": r["ts"]}
