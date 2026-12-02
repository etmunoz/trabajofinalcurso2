# --8<-- encabezado-grupo
# Archivo: tests/test_visor_observabilidad.py
# Objetivo: Cubrir las vistas de observabilidad del monitor y la auditoría de quién cambió qué.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261202
# Última modificación: 20261202
# --8<-- fin-encabezado-grupo

"""Pruebas de las fases 4 y 5: **mostrar** lo que la traza guarda, y **auditar** quién cambia qué.

Las tres propiedades que importan, en orden:

1. **Las vistas son de lectura, así que un `lector` las ve.** Investigar una ejecución es
   exactamente lo que un revisor necesita poder hacer; si el visor quedara solo para admins, el
   rol de revisión no serviría para lo que se creó.
2. **La auditoría nunca guarda un secreto.** Dice que alguien cambió una clave, no cuál: si no, el
   historial de cambios sería el peor lugar del sistema.
3. **Una vista no puede tumbar el monitor.** Si la base no responde, la vista dice "sin registros".
"""
import threading
import urllib.error
import urllib.parse
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

from src.agente_catering import registro
from src.canales import monitor, sesion
from src.canales import vistas_traza as vistas
from src.config import almacen
from src.observabilidad import traza

TABLA = {"jefa": "admin", "super": "supervisor", "profe": "lector", "vende": "user"}


@pytest.fixture(autouse=True)
def limpio():
    traza._ORDEN.clear()
    traza.ejecucion_actual.set("")
    try:
        with almacen.conn(traza.DDL, traza._FIRMA) as db:
            for t in ("pasos", "externos", "auditoria"):
                db.execute(f"DELETE FROM {t}")  # noqa: S608
    except Exception:  # noqa: BLE001
        pass
    yield


@pytest.fixture
def servidor(monkeypatch):
    monkeypatch.setattr(monitor, "COOKIE_SEGURA", False)
    monkeypatch.setattr(monitor, "SESIONES", sesion.Sesiones("tfc2mon"))
    monkeypatch.setattr(monitor.usuarios, "verificar", lambda u, c: c == "clave-ok" and u in TABLA)
    monkeypatch.setattr(sesion.usuarios, "listar",
                        lambda: [{"usuario": u, "rol": r, "debe_cambiar": 0} for u, r in TABLA.items()])
    monkeypatch.setattr(monitor.memoria, "registrar_evento", lambda *a, **k: None)
    srv = ThreadingHTTPServer(("127.0.0.1", 0), monitor.Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()


def _pedir(url, cookie=None):
    req = urllib.request.Request(url)
    if cookie:
        req.add_header("Cookie", cookie)

    class _NoSigue(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None

    try:
        with urllib.request.build_opener(_NoSigue).open(req, timeout=5) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


def _entrar(base, usuario):
    cuerpo = urllib.parse.urlencode({"usuario": usuario, "clave": "clave-ok"}).encode()
    req = urllib.request.Request(base + "/login", data=cuerpo, method="POST")

    class _NoSigue(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None

    try:
        with urllib.request.build_opener(_NoSigue).open(req, timeout=5) as r:
            ck = r.headers.get("Set-Cookie")
    except urllib.error.HTTPError as e:
        ck = e.headers.get("Set-Cookie")
    return (ck or "").split(";")[0]


# --- las vistas se sirven, y un lector las ve ---------------------------------------------------
@pytest.mark.parametrize("ruta", ["/ejecuciones", "/lentitud", "/externos", "/auditoria"])
def test_un_lector_ve_todas_las_vistas(servidor, ruta):
    """Si el visor quedara solo para admins, el rol de revisión no serviría para lo que se creó."""
    code, cuerpo = _pedir(servidor + ruta, cookie=_entrar(servidor, "profe"))
    assert code == 200
    assert "solo lectura" in cuerpo.lower()


@pytest.mark.parametrize("ruta", ["/ejecuciones", "/lentitud", "/externos", "/auditoria", "/ejecucion?id=x"])
def test_sin_sesion_ninguna_vista_se_sirve(servidor, ruta):
    assert _pedir(servidor + ruta)[0] == 303


def test_un_vendedor_no_ve_el_visor(servidor):
    assert _pedir(servidor + "/ejecuciones", cookie=_entrar(servidor, "vende"))[0] == 403


# --- la línea de tiempo de una ejecución --------------------------------------------------------
def test_la_traza_de_una_ejecucion_muestra_sus_pasos(servidor):
    registro.abrir_ejecucion("v-1", "ana", "vendedor", "h", "cotiza un matrimonio")
    traza.registrar("v-1", "clasificar", "nodo", 12)
    traza.registrar("v-1", "costear_menu", "herramienta", 1800)
    traza.registrar("v-1", "consultar_clima_evento", "herramienta", 60, "error", "TimeoutError: A2A")
    registro.registrar_ejecucion({"id": "v-1", "intencion": "cotizar", "desenlace": "ok (P1)",
                                  "duracion_ms": 1900, "ruta": ["a", "b"]})
    traza.ejecucion_actual.set("v-1")
    traza.registrar_externo(traza.GEMINI, "flash", 700)
    code, cuerpo = _pedir(servidor + "/ejecucion?id=v-1", cookie=_entrar(servidor, "profe"))
    assert code == 200
    for esperado in ("clasificar", "costear_menu", "1800 ms", "TimeoutError", "cotiza un matrimonio",
                     "gemini", "700 ms"):
        assert esperado in cuerpo, esperado


def test_una_ejecucion_que_no_existe_lo_dice_sin_reventar(servidor):
    code, cuerpo = _pedir(servidor + "/ejecucion?id=no-existe", cookie=_entrar(servidor, "jefa"))
    assert code == 200 and "No hay ninguna ejecución" in cuerpo


def test_una_ejecucion_vieja_sin_traza_lo_explica(servidor):
    """Las ejecuciones anteriores a esta fase no tienen pasos: la vista no puede parecer rota."""
    registro.abrir_ejecucion("v-2", "ana", "vendedor", "h", "p")
    registro.registrar_ejecucion({"id": "v-2", "desenlace": "ok", "duracion_ms": 10})
    cuerpo = _pedir(servidor + "/ejecucion?id=v-2", cookie=_entrar(servidor, "jefa"))[1]
    assert "Sin traza paso a paso" in cuerpo


def test_el_filtro_de_estado_separa_las_que_fallaron(servidor):
    registro.abrir_ejecucion("v-3", "ana", "vendedor", "h", "sana")
    registro.registrar_ejecucion({"id": "v-3", "desenlace": "ok", "duracion_ms": 5})
    registro.abrir_ejecucion("v-4", "ana", "vendedor", "h", "caida")
    registro.marcar_error("v-4", "RuntimeError: boom", "clasificar")
    ck = _entrar(servidor, "jefa")
    solo_error = _pedir(servidor + "/ejecuciones?estado=error", cookie=ck)[1]
    assert "v-4" in solo_error and "v-3" not in solo_error


def test_el_panel_avisa_de_las_ejecuciones_colgadas():
    """Una ejecución pegada es invisible de otra forma; el aviso es el que la hace notar."""
    registro.abrir_ejecucion("v-5", "ana", "vendedor", "h", "colgada")
    html = vistas.ejecuciones()
    assert "en curso" in html.lower()


# --- auditoría ------------------------------------------------------------------------------------
def test_la_auditoria_no_guarda_el_valor_de_un_secreto():
    """Si lo guardara, el historial de cambios sería el peor lugar del sistema."""
    resumen = traza._sin_secretos({"usuario": "ana", "clave": "s3cr3t-real", "rol": "admin", "csrf": "t"})
    assert "s3cr3t-real" not in resumen
    assert "clave=(oculto)" in resumen and "usuario=ana" in resumen
    assert "csrf" not in resumen, "el token no aporta nada al historial"


@pytest.mark.parametrize("campo", ["clave", "nueva", "smtp_pass", "api_key", "valor", "token"])
def test_todos_los_campos_sensibles_quedan_tapados(campo):
    assert "(oculto)" in traza._sin_secretos({campo: "secreto"})


def test_la_auditoria_registra_quien_y_sobre_que(servidor):
    traza.registrar_auditoria("jefa", "administracion", "/usuarios/rol", "vende", "rol=supervisor")
    traza.registrar_auditoria("profe", "administracion", "/usuarios/baja", "vende",
                              "sin permiso para accionar", "rechazado")
    cuerpo = _pedir(servidor + "/auditoria", cookie=_entrar(servidor, "jefa"))[1]
    assert "jefa" in cuerpo and "/usuarios/rol" in cuerpo
    assert "profe" in cuerpo and "rechazado" in cuerpo, "el intento rechazado también queda"


def test_la_poda_no_borra_la_auditoria():
    """El detalle de una ejecución de hace un mes ya no sirve; «quién cambió la allowlist» no caduca."""
    traza.registrar("p-1", "nodo", "nodo", 1)
    traza.registrar_externo(traza.SMTP, "enviar", 1)
    traza.registrar_auditoria("jefa", "administracion", "/usuarios/add", "nuevo")
    traza.podar(dias=-1)
    assert traza.pasos_de("p-1") == [] and traza.llamadas_externas() == []
    assert len(traza.auditoria()) == 1, "la auditoría sobrevive a la poda"


# --- robustez --------------------------------------------------------------------------------------
@pytest.mark.parametrize("vista", ["ejecuciones", "lentitud", "externos", "auditoria", "resumen"])
def test_una_vista_no_puede_tumbar_el_monitor(monkeypatch, vista):
    monkeypatch.setattr(almacen, "conn", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("caido")))
    html = getattr(vistas, vista)()
    assert isinstance(html, str) and html, "devuelve algo legible, no una excepción"
