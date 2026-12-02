# --8<-- encabezado-grupo
# Archivo: src/config/almacen.py
# Objetivo: Helper de almacenamiento PostgreSQL primario (durable) + InMem fallback, para los stores de config/usuarios.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261128
# Última modificación: 20261202
# --8<-- fin-encabezado-grupo
"""Capa de acceso compartida: **PostgreSQL primario** (durable, con `PG_DSN`) y **InMem** (SQLite en
memoria, volátil) como fallback cuando la conexión a PostgreSQL falla — misma tolerancia que
`src/memoria/bd.py`. Lo usan `ajustes.py`, `estado.py` y `usuarios.py` (adiós a `config.sqlite`/
`usuarios.sqlite` en disco).

Cada store declara su DDL (compatible con PostgreSQL y SQLite: solo `TEXT`/`INTEGER`/`PRIMARY KEY`) y una
firma única, y abre conexiones con `conn(ddl, firma)`. SQL con placeholders `%s` (se traducen a `?` en
InMem); acceso a filas por nombre (`fila["col"]`) y `dict(fila)` — válido en ambos backends.
"""
from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager

from dotenv import load_dotenv

load_dotenv()

PG_DSN = os.environ.get("PG_DSN", "").strip()

_DICT_ROW = None
_MEM: sqlite3.Connection | None = None
_PG_DDL_DONE: set[str] = set()
_MEM_DDL_DONE: set[str] = set()


def _mem() -> sqlite3.Connection:
    """Conexión InMem (SQLite :memory:) singleton del proceso (compartida por los stores de config)."""
    global _MEM
    if _MEM is None:
        c = sqlite3.connect(":memory:", check_same_thread=False)
        c.row_factory = sqlite3.Row
        _MEM = c
    return _MEM


def _pg_connect():
    global _DICT_ROW
    import psycopg  # import perezoso

    if _DICT_ROW is None:
        from psycopg.rows import dict_row

        _DICT_ROW = dict_row
    return psycopg.connect(PG_DSN)


class _Db:
    def __init__(self, conn, backend: str):
        self.conn = conn
        self.backend = backend

    def execute(self, sql: str, params: tuple = ()):  # noqa: ANN001
        if self.backend == "pg":
            cur = self.conn.cursor(row_factory=_DICT_ROW)
            cur.execute(sql, params)
            return cur
        return self.conn.execute(sql.replace("%s", "?"), params)


@contextmanager
def conn(ddl: list[str], firma: str):
    """Entrega la conexión activa (PostgreSQL si hay `PG_DSN` alcanzable, si no InMem). Aplica `ddl`
    (idempotente) una vez por proceso y backend. Hace commit al cerrar."""
    c = None
    if PG_DSN:
        try:
            c = _pg_connect()
            if firma not in _PG_DDL_DONE:
                with c.cursor() as cur:
                    for stmt in ddl:
                        cur.execute(stmt)
                c.commit()
                _PG_DDL_DONE.add(firma)
        except Exception:  # noqa: BLE001 - conexión/DDL caída -> fallback InMem
            if c is not None:
                try:
                    c.close()
                except Exception:  # noqa: BLE001
                    pass
            c = None
    if c is not None:
        try:
            yield _Db(c, "pg")
            c.commit()
        except Exception:
            try:
                c.rollback()
            except Exception:  # noqa: BLE001
                pass
            raise
        finally:
            try:
                c.close()
            except Exception:  # noqa: BLE001
                pass
    else:
        mc = _mem()
        if firma not in _MEM_DDL_DONE:
            mc.executescript(";\n".join(ddl))
            _MEM_DDL_DONE.add(firma)
        yield _Db(mc, "mem")
        mc.commit()


_MIGRADO: set[str] = set()


def migrar(sentencias: list[str], firma: str) -> list[str]:
    """Objetivo: aplicar cambios de esquema sobre tablas que YA tienen datos (típicamente
    `ALTER TABLE ... ADD COLUMN`), sin arriesgar el almacén.

    Por qué existe y no va en el `ddl` de `conn()`: ahí el DDL corre **dentro** del `try` que, al
    fallar, cae a InMem. Un `ALTER` que no aplica —porque la columna ya está, o porque SQLite no
    soporta `IF NOT EXISTS` en `ADD COLUMN`— mandaría **todo el store a memoria en silencio**, y
    eso se vería como "se perdieron los datos". Acá cada sentencia va en su propio try: si no
    aplica, se ignora y se sigue.

    Entradas: sentencias (list[str]) idealmente idempotentes; firma (str) para correrlo una vez
    por proceso. Salida: list[str] — las sentencias que fallaron (vacía si todas aplicaron).
    Errores: no lanza. Una migración que no aplica no puede tumbar la aplicación."""
    if firma in _MIGRADO or not PG_DSN:
        # Sin PG_DSN el backend es InMem y la tabla se crea de cero en cada proceso, con el
        # esquema nuevo ya completo: no hay nada que migrar.
        _MIGRADO.add(firma)
        return []
    fallidas: list[str] = []
    c = None
    try:
        c = _pg_connect()
        for stmt in sentencias:
            try:
                with c.cursor() as cur:
                    cur.execute(stmt)
                c.commit()
            except Exception:  # noqa: BLE001 - ya aplicada o no soportada: se ignora
                fallidas.append(stmt)
                try:
                    c.rollback()
                except Exception:  # noqa: BLE001
                    pass
    except Exception:  # noqa: BLE001 - sin conexión no hay nada que migrar
        fallidas = list(sentencias)
    finally:
        if c is not None:
            try:
                c.close()
            except Exception:  # noqa: BLE001
                pass
    _MIGRADO.add(firma)
    return fallidas


def backend() -> str:
    """Backend activo ('pg' | 'mem'), para diagnóstico."""
    try:
        with conn(["CREATE TABLE IF NOT EXISTS _ping (x INTEGER)"], "_ping") as db:
            return db.backend
    except Exception:  # noqa: BLE001
        return "mem"
