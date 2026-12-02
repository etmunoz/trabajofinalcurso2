# --8<-- encabezado-grupo
# Archivo: src/observabilidad/traza.py
# Objetivo: Traza paso a paso de cada ejecución: qué corrió, cuánto tardó y si falló.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261202
# Última modificación: 20261202
# --8<-- fin-encabezado-grupo

"""Traza **paso a paso** de cada ejecución del agente principal.

## Por qué existe

La tabla `ejecuciones` deja una fila por petición con su **ruta** y su **duración total**. Eso
alcanza para demostrar que el flujo corrió, pero no para entenderlo:

- `duracion_ms` es el total. Si una cotización tarda 9 s, no dice si fue Gemini, el A2A del clima
  o el RAG.
- La fila se escribe en un nodo que está **al final del grafo**. Una ejecución que lanza una
  excepción en medio no deja **ninguna** fila: justo las que hay que investigar son las que no
  dejaban rastro.
- `fallos` —qué herramienta falló y cuántas veces— vivía en el estado del grafo y **no se
  guardaba**.

## Qué guarda

Una fila por paso en `pasos`, escrita **mientras corre**, no al final:

    (id_ejecucion, orden)  clave natural: un paso por ejecución y posición
    nombre                 'clasificar', 'costear_menu', 'consultar_clima_evento'…
    tipo                   'nodo' | 'herramienta' | 'externo'
    ms                     cuánto tardó ESE paso
    resultado              'ok' | 'error'
    detalle                en un error, el tipo de excepción y su mensaje recortado

La clave es natural a propósito: evita `SERIAL`/`AUTOINCREMENT`, que se escriben distinto en
PostgreSQL y en SQLite, y hace imposible duplicar un paso.

## Lo que NO hace

**No cambia el comportamiento.** Si la traza no se puede escribir, se pierde la traza y el flujo
sigue: ninguna función de este módulo lanza. Un sistema de observabilidad que tumba lo observado
es peor que no tener observabilidad.
"""
from __future__ import annotations

import time
from datetime import datetime
from zoneinfo import ZoneInfo

from src.config import almacen

_TZ = ZoneInfo("America/Santiago")
_FIRMA = "observabilidad_v1"

DDL = [
    "CREATE TABLE IF NOT EXISTS pasos (id_ejecucion TEXT NOT NULL, orden INTEGER NOT NULL, "
    "nombre TEXT, tipo TEXT, ms INTEGER, resultado TEXT, detalle TEXT, ts TEXT, "
    "PRIMARY KEY (id_ejecucion, orden))",
]

# Orden del próximo paso de cada ejecución. En memoria del proceso a propósito: el grafo corre
# entero en un proceso, y así no hace falta un SELECT por paso para saber en qué posición va.
# Se limpia al cerrar la ejecución (`cerrar`), para que el diccionario no crezca sin techo.
_ORDEN: dict[str, int] = {}
MAX_DETALLE = 400


def _ahora() -> str:
    return datetime.now(_TZ).isoformat(timespec="milliseconds")


def _siguiente(id_ejecucion: str) -> int:
    n = _ORDEN.get(id_ejecucion, 0) + 1
    _ORDEN[id_ejecucion] = n
    return n


def cerrar(id_ejecucion: str) -> None:
    """Objetivo: olvidar el contador de una ejecución terminada.
    Entradas: id_ejecucion (str). Salida: None."""
    _ORDEN.pop(id_ejecucion, None)


def registrar(id_ejecucion: str, nombre: str, tipo: str, ms: int,
              resultado: str = "ok", detalle: str = "") -> None:
    """Objetivo: anotar un paso. Entradas: id_ejecucion, nombre, tipo ('nodo'|'herramienta'|
    'externo'), ms (int), resultado ('ok'|'error'), detalle (str). Salida: None.
    Errores: **no lanza nunca**. Perder la traza no puede costar la respuesta al usuario."""
    if not id_ejecucion:
        return
    orden = _siguiente(id_ejecucion)
    try:
        with almacen.conn(DDL, _FIRMA) as db:
            db.execute("INSERT INTO pasos (id_ejecucion, orden, nombre, tipo, ms, resultado, detalle, ts) "
                       "VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
                       (id_ejecucion, orden, nombre, tipo, int(ms), resultado,
                        (detalle or "")[:MAX_DETALLE], _ahora()))
    except Exception:  # noqa: BLE001 - la traza es un medio, no el fin
        pass


def cronometrar(fn, tipo: str = "nodo"):
    """Objetivo: envolver un nodo del grafo para que deje su paso en la traza, con su duración y,
    si lanza, el error — **y volver a lanzar**, para no cambiar el comportamiento del grafo.

    Entradas: fn (callable) el nodo; tipo (str) con qué etiqueta se anota.
    Salida: callable con el mismo nombre y contrato que `fn`.

    El `id_ejecucion` se lee del estado, donde lo pone el gateway antes de invocar: así el primer
    nodo ya puede anotarse, en vez de esperar a que el grafo llegue al final."""
    nombre = getattr(fn, "__name__", str(fn))

    def envuelto(estado):
        idx = (estado or {}).get("id_ejecucion", "") if isinstance(estado, dict) else ""
        t0 = time.perf_counter()
        try:
            salida = fn(estado)
        except Exception as e:
            registrar(idx, nombre, tipo, (time.perf_counter() - t0) * 1000,
                      "error", f"{type(e).__name__}: {e}")
            raise
        registrar(idx, nombre, tipo, (time.perf_counter() - t0) * 1000)
        return salida

    envuelto.__name__ = nombre      # LangGraph nombra el nodo con esto
    envuelto.__doc__ = fn.__doc__
    return envuelto


# --- consulta -----------------------------------------------------------------------------------
def pasos_de(id_ejecucion: str) -> list[dict]:
    """Objetivo: la traza de una ejecución, en orden. Entradas: id_ejecucion (str).
    Salida: list[dict] — vacía si no hay traza (o si la BD no responde)."""
    try:
        with almacen.conn(DDL, _FIRMA) as db:
            return [dict(x) for x in db.execute(
                "SELECT * FROM pasos WHERE id_ejecucion=%s ORDER BY orden", (id_ejecucion,)).fetchall()]
    except Exception:  # noqa: BLE001
        return []


def _percentil(valores: list[int], p: float) -> int:
    """Objetivo: percentil por el método del más cercano, suficiente para mirar lentitud.
    Entradas: valores (list[int]) desordenados; p (float) entre 0 y 1. Salida: int."""
    if not valores:
        return 0
    orden = sorted(valores)
    i = min(len(orden) - 1, max(0, round(p * (len(orden) - 1))))
    return int(orden[i])


def lentitud(limite: int = 2000) -> list[dict]:
    """Objetivo: dónde se va el tiempo, agrupado por paso.
    Entradas: limite (int) cuántos pasos recientes mirar.
    Salida: list[dict] — {nombre, tipo, veces, p50, p95, max, errores}, de mayor p95 a menor.

    Se agrupa en Python y no en SQL a propósito: los percentiles se escriben distinto en
    PostgreSQL y en SQLite, y este módulo tiene que funcionar igual en los dos."""
    try:
        with almacen.conn(DDL, _FIRMA) as db:
            filas = [dict(x) for x in db.execute(
                "SELECT nombre, tipo, ms, resultado FROM pasos ORDER BY ts DESC LIMIT %s",
                (int(limite),)).fetchall()]
    except Exception:  # noqa: BLE001
        return []
    agrupado: dict[tuple, dict] = {}
    for f in filas:
        clave = (f["nombre"], f["tipo"])
        g = agrupado.setdefault(clave, {"nombre": f["nombre"], "tipo": f["tipo"], "ms": [], "errores": 0})
        g["ms"].append(int(f["ms"] or 0))
        if f["resultado"] == "error":
            g["errores"] += 1
    salida = [{"nombre": g["nombre"], "tipo": g["tipo"], "veces": len(g["ms"]),
               "p50": _percentil(g["ms"], 0.5), "p95": _percentil(g["ms"], 0.95),
               "max": max(g["ms"]), "errores": g["errores"]}
              for g in agrupado.values()]
    return sorted(salida, key=lambda x: x["p95"], reverse=True)


def errores_recientes(n: int = 30) -> list[dict]:
    """Objetivo: los últimos pasos que fallaron, para ver qué se está rompiendo.
    Entradas: n (int). Salida: list[dict]."""
    try:
        with almacen.conn(DDL, _FIRMA) as db:
            return [dict(x) for x in db.execute(
                "SELECT * FROM pasos WHERE resultado=%s ORDER BY ts DESC LIMIT %s",
                ("error", int(n))).fetchall()]
    except Exception:  # noqa: BLE001
        return []


def podar(dias: int = 14) -> int:
    """Objetivo: borrar el detalle viejo, para no crecer sin techo en la instancia compartida.
    El resumen por ejecución vive en `ejecuciones` y **no se toca**: se pierde el detalle paso a
    paso de hace semanas, que es el que ya no sirve para mejorar nada.
    Entradas: dias (int) cuántos días conservar. Salida: int — filas borradas (0 si falla)."""
    corte = (datetime.now(_TZ).timestamp() - dias * 86400)
    limite = datetime.fromtimestamp(corte, _TZ).isoformat(timespec="milliseconds")
    try:
        with almacen.conn(DDL, _FIRMA) as db:
            cur = db.execute("DELETE FROM pasos WHERE ts < %s", (limite,))
            return cur.rowcount if cur.rowcount and cur.rowcount > 0 else 0
    except Exception:  # noqa: BLE001
        return 0
