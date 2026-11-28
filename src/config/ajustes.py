# --8<-- encabezado-grupo
# Archivo: src/config/ajustes.py
# Objetivo: Almacén de ajustes (clave/valor) en PostgreSQL+InMem para configurar secretos por la web (p. ej. GOOGLE_API_KEY).
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261117 1845
# Última modificación: 20261128
# --8<-- fin-encabezado-grupo

"""Almacén de ajustes (clave/valor) como alternativa al .env para ciertos secretos.

Solo se admiten claves de una allowlist (PERMITIDAS). El `.env`/EnvironmentFile SIEMPRE tiene prioridad
(ver src/config/bootstrap.py): esto es un ingreso alternativo, no un reemplazo. **Persistencia:
PostgreSQL primario + InMem fallback** (ver src/config/almacen.py); ya no usa `config.sqlite` en disco.
"""
from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from src.config import almacen

_TZ = ZoneInfo("America/Santiago")
PERMITIDAS = ("GOOGLE_API_KEY", "API_KEY", "SMTP_PASS", "REDIS_URL", "RAG_BACKEND", "REDIS_INDEX")
DDL = ["CREATE TABLE IF NOT EXISTS config (clave TEXT PRIMARY KEY, valor TEXT, ts TEXT)"]


def _ahora() -> str:
    return datetime.now(_TZ).isoformat(timespec="seconds")


def set(clave: str, valor: str) -> bool:
    """Objetivo: guardar un ajuste permitido. Salida: True si se guardó."""
    if clave not in PERMITIDAS or not valor:
        return False
    with almacen.conn(DDL, "config") as db:
        db.execute("INSERT INTO config (clave, valor, ts) VALUES (%s,%s,%s) "
                   "ON CONFLICT (clave) DO UPDATE SET valor=excluded.valor, ts=excluded.ts",
                   (clave, valor, _ahora()))
    return True


def get(clave: str, default=None):
    """Objetivo: leer un ajuste. Salida: su valor o default."""
    with almacen.conn(DDL, "config") as db:
        r = db.execute("SELECT valor FROM config WHERE clave=%s", (clave,)).fetchone()
    return r["valor"] if r else default


def todos() -> dict:
    """Objetivo: todos los ajustes (para el bootstrap)."""
    with almacen.conn(DDL, "config") as db:
        return {row["clave"]: row["valor"] for row in db.execute("SELECT clave, valor FROM config").fetchall()}


def estados() -> dict:
    """Objetivo: por cada clave permitida, si está definida (True/False) — sin exponer el valor."""
    t = todos()
    return {k: bool(t.get(k)) for k in PERMITIDAS}
