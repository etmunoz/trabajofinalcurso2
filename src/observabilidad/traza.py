# --8<-- encabezado-grupo
# Archivo: src/observabilidad/traza.py
# Objetivo: Traza paso a paso de cada ejecución: qué corrió, cuánto tardó y si falló.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261202
# Última modificación: 20261203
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

import contextvars
import threading
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from src.config import almacen

_TZ = ZoneInfo("America/Santiago")
_FIRMA = "observabilidad_v1"

DDL = [
    "CREATE TABLE IF NOT EXISTS pasos (id_ejecucion TEXT NOT NULL, orden INTEGER NOT NULL, "
    "nombre TEXT, tipo TEXT, ms INTEGER, resultado TEXT, detalle TEXT, ts TEXT, "
    "PRIMARY KEY (id_ejecucion, orden))",
    # Una fila por llamada a un tercero. `id` es un uuid y no un autoincremental: `SERIAL` y
    # `AUTOINCREMENT` se escriben distinto en PostgreSQL y SQLite, y este módulo corre en los dos.
    "CREATE TABLE IF NOT EXISTS externos (id TEXT PRIMARY KEY, ts TEXT, servicio TEXT, "
    "operacion TEXT, ms INTEGER, resultado TEXT, codigo TEXT, detalle TEXT, id_ejecucion TEXT)",
    # Quién cambió qué, en el monitor y en la administración. Hasta ahora esas dos apps hacían CRUD
    # de usuarios, allowlist, catálogo y secretos sin dejar rastro de quién lo había hecho.
    "CREATE TABLE IF NOT EXISTS auditoria (id TEXT PRIMARY KEY, ts TEXT, usuario TEXT, sitio TEXT, "
    "accion TEXT, objeto TEXT, detalle TEXT, resultado TEXT)",
]

# Servicios que el sistema no controla. Se nombran acá para que el visor no dependa de lo que
# alguien escribió a mano en una llamada.
GEMINI, OPEN_METEO, MET_NORWAY = "gemini", "open-meteo", "met.no"
A2A, MCP_EXTERNO, MCP_PROPIO = "a2a", "mcp-meteosource", "mcp-propio"
SMTP, REDIS = "smtp", "redis"

# De qué ejecución viene la llamada que está corriendo. Va en un ContextVar porque los módulos que
# hablan con terceros —`fuentes.py`, `correo.py`, `rag.py`— están a varias capas del gateway y
# pasarles el id por parámetro obligaría a cambiar firmas en media aplicación para un dato de
# diagnóstico. Si no está, la fila queda sin ejecución asociada: se pierde el enlace, no el dato.
ejecucion_actual: contextvars.ContextVar[str] = contextvars.ContextVar("ejecucion_actual", default="")

# Orden del próximo paso de cada ejecución. En memoria del proceso a propósito: el grafo corre
# entero en un proceso, y así no hace falta un SELECT por paso para saber en qué posición va.
# Se limpia al cerrar la ejecución (`cerrar`), para que el diccionario no crezca sin techo.
_ORDEN: dict[str, int] = {}
MAX_DETALLE = 400


def _ahora() -> str:
    """Objetivo: marca de tiempo ordenable. Entradas: ninguna. Salida: str ISO con microsegundos.

    Microsegundos y no milisegundos porque estas filas **se ordenan por `ts`** para saber cuál fue
    el último error de un servicio, y dos llamadas en el mismo milisegundo empatan: con el empate,
    el orden lo decide el motor y «el último error» puede ser el primero (lo cazó una prueba). La
    precisión no es por exactitud, es para romper el empate. Aun así, una máquina rápida da dos
    llamadas en el mismo microsegundo: por eso la marca nunca repite la anterior (+1 µs)."""
    global _ULTIMA
    with _CANDADO:
        ahora = datetime.now(_TZ)
        _ULTIMA = ahora if _ULTIMA is None or ahora > _ULTIMA else _ULTIMA + timedelta(microseconds=1)
        return _ULTIMA.isoformat(timespec="microseconds")


_ULTIMA: datetime | None = None
_CANDADO = threading.Lock()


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


# --- auditoría: quién cambió qué ----------------------------------------------------------------
# Campos de formulario cuyo VALOR nunca se guarda. La auditoría dice que alguien cambió la clave de
# alguien; decir cuál la convertiría en el peor lugar del sistema.
_NO_GUARDAR = ("clave", "pass", "nueva", "valor", "token", "secret", "key")


def _sin_secretos(datos: dict) -> str:
    """Objetivo: resumir un formulario para la auditoría, tapando los valores sensibles.
    Entradas: datos (dict) el formulario. Salida: str — 'campo=valor' separados por coma."""
    partes = []
    for k, v in (datos or {}).items():
        if k == "csrf":
            continue
        oculto = any(m in k.lower() for m in _NO_GUARDAR)
        partes.append(f"{k}=(oculto)" if oculto else f"{k}={str(v)[:60]}")
    return ", ".join(partes)


def registrar_auditoria(usuario: str, sitio: str, accion: str, objeto: str = "",
                        detalle: str = "", resultado: str = "ok") -> None:
    """Objetivo: anotar una acción que **cambia datos**, con quién la hizo.
    Entradas: usuario (str) quién; sitio ('administracion'|'monitor'); accion (str) la ruta o el
    verbo; objeto (str) sobre qué; detalle (str) **sin secretos**; resultado ('ok'|'rechazado').
    Salida: None. Errores: no lanza."""
    try:
        with almacen.conn(DDL, _FIRMA) as db:
            db.execute("INSERT INTO auditoria (id, ts, usuario, sitio, accion, objeto, detalle, "
                       "resultado) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
                       (uuid.uuid4().hex, _ahora(), usuario, sitio, accion, str(objeto)[:120],
                        (detalle or "")[:MAX_DETALLE], resultado))
    except Exception:  # noqa: BLE001
        pass


def auditoria(n: int = 60, usuario: str = "") -> list[dict]:
    """Objetivo: el historial de cambios, lo más reciente primero.
    Entradas: n (int); usuario (str) filtro opcional. Salida: list[dict]."""
    try:
        with almacen.conn(DDL, _FIRMA) as db:
            if usuario:
                cur = db.execute("SELECT * FROM auditoria WHERE usuario=%s ORDER BY ts DESC LIMIT %s",
                                 (usuario, int(n)))
            else:
                cur = db.execute("SELECT * FROM auditoria ORDER BY ts DESC LIMIT %s", (int(n),))
            return [dict(x) for x in cur.fetchall()]
    except Exception:  # noqa: BLE001
        return []


# --- servicios externos -------------------------------------------------------------------------
def registrar_externo(servicio: str, operacion: str, ms: float, resultado: str = "ok",
                      codigo: str = "", detalle: str = "") -> None:
    """Objetivo: anotar una llamada a un tercero, con su latencia y su resultado.
    Entradas: servicio (una de las constantes de arriba), operacion (str), ms (float),
    resultado ('ok'|'error'), codigo (str) p. ej. '503', detalle (str).
    Salida: None. Errores: **no lanza nunca**."""
    try:
        with almacen.conn(DDL, _FIRMA) as db:
            db.execute("INSERT INTO externos (id, ts, servicio, operacion, ms, resultado, codigo, "
                       "detalle, id_ejecucion) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                       (uuid.uuid4().hex, _ahora(), servicio, operacion, int(ms), resultado,
                        str(codigo or "")[:40], (detalle or "")[:MAX_DETALLE],
                        ejecucion_actual.get("")))
    except Exception:  # noqa: BLE001
        pass


@contextmanager
def externo(servicio: str, operacion: str):
    """Objetivo: medir una llamada a un tercero y dejarla registrada, pase lo que pase.

    Uso:
        with traza.externo(traza.OPEN_METEO, "forecast"):
            datos = _get(url)

    Si la llamada lanza, se anota el error **y la excepción sigue su camino**: quien llamaba ya
    sabe degradar (caer a MET Norway, a la réplica local, a C7). La traza no decide nada.

    Entradas: servicio (str), operacion (str). Salida: contexto.
    Errores: propaga los de la llamada; los propios se tragan."""
    t0 = time.perf_counter()
    try:
        yield
    except Exception as e:
        codigo = str(getattr(e, "code", "") or getattr(e, "status", "") or "")
        registrar_externo(servicio, operacion, (time.perf_counter() - t0) * 1000,
                          "error", codigo, f"{type(e).__name__}: {e}")
        raise
    registrar_externo(servicio, operacion, (time.perf_counter() - t0) * 1000)


def salud_externa(horas: int = 24) -> list[dict]:
    """Objetivo: por servicio, cómo se ha portado: cuántas llamadas, cuántas fallaron, latencia y
    el último error. Es lo que contesta «qué servicio externo no funciona» **con historia**, en vez
    de solo ahora mismo.
    Entradas: horas (int) ventana a mirar.
    Salida: list[dict] — {servicio, llamadas, errores, pct_error, p50, p95, ultimo_error, ultimo_ok},
    con los más problemáticos primero."""
    desde = (datetime.now(_TZ) - timedelta(hours=horas)).isoformat(timespec="microseconds")
    try:
        with almacen.conn(DDL, _FIRMA) as db:
            filas = [dict(x) for x in db.execute(
                "SELECT * FROM externos WHERE ts >= %s ORDER BY ts DESC", (desde,)).fetchall()]
    except Exception:  # noqa: BLE001
        return []
    por: dict[str, dict] = {}
    for f in filas:
        g = por.setdefault(f["servicio"], {"servicio": f["servicio"], "ms": [], "errores": 0,
                                           "ultimo_error": "", "ultimo_ok": ""})
        g["ms"].append(int(f["ms"] or 0))
        if f["resultado"] == "error":
            g["errores"] += 1
            if not g["ultimo_error"]:      # las filas vienen de la más nueva a la más vieja
                g["ultimo_error"] = f"{f['ts'][:19]} · {f['operacion']} · {f['detalle']}"
        elif not g["ultimo_ok"]:
            g["ultimo_ok"] = f["ts"][:19]
    salida = []
    for g in por.values():
        n = len(g["ms"])
        salida.append({"servicio": g["servicio"], "llamadas": n, "errores": g["errores"],
                       "pct_error": round(100 * g["errores"] / n, 1) if n else 0.0,
                       "p50": _percentil(g["ms"], 0.5), "p95": _percentil(g["ms"], 0.95),
                       "ultimo_error": g["ultimo_error"], "ultimo_ok": g["ultimo_ok"]})
    return sorted(salida, key=lambda x: (x["pct_error"], x["p95"]), reverse=True)


def llamadas_externas(n: int = 40, servicio: str = "") -> list[dict]:
    """Objetivo: las últimas llamadas a terceros, para mirar una por una.
    Entradas: n (int); servicio (str) filtro opcional. Salida: list[dict]."""
    try:
        with almacen.conn(DDL, _FIRMA) as db:
            if servicio:
                cur = db.execute("SELECT * FROM externos WHERE servicio=%s ORDER BY ts DESC LIMIT %s",
                                 (servicio, int(n)))
            else:
                cur = db.execute("SELECT * FROM externos ORDER BY ts DESC LIMIT %s", (int(n),))
            return [dict(x) for x in cur.fetchall()]
    except Exception:  # noqa: BLE001
        return []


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
    Alcanza a `pasos` y a `externos`. El resumen por ejecución vive en `ejecuciones` y **no se
    toca**: se pierde el detalle paso a paso de hace semanas, que es el que ya no sirve para
    mejorar nada.
    Entradas: dias (int) cuántos días conservar. Salida: int — filas borradas (0 si falla)."""
    # El corte se arma con la MISMA precisión que `_ahora()`: si no, la comparación de cadenas
    # entre un `ts` con microsegundos y un límite con milisegundos no significa lo que parece.
    limite = (datetime.now(_TZ) - timedelta(days=dias)).isoformat(timespec="microseconds")
    borradas = 0
    try:
        with almacen.conn(DDL, _FIRMA) as db:
            # `auditoria` queda fuera a propósito: el detalle de una ejecución de hace un mes ya
            # no sirve para mejorar nada, pero "quién cambió la allowlist" no caduca.
            for tabla in ("pasos", "externos"):
                cur = db.execute(f"DELETE FROM {tabla} WHERE ts < %s", (limite,))  # noqa: S608
                if cur.rowcount and cur.rowcount > 0:
                    borradas += cur.rowcount
    except Exception:  # noqa: BLE001
        return 0
    return borradas
