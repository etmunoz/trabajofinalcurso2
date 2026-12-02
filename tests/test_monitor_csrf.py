# --8<-- encabezado-grupo
# Archivo: tests/test_monitor_csrf.py
# Objetivo: Pruebas offline del monitor: login por sesión con roles, token CSRF en todo POST y aprobador fijado por el servidor.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261130 2044
# Última modificación: 20261202
# --8<-- fin-encabezado-grupo

"""El monitor entra por **sesión**, con los usuarios de la única tabla del proyecto.

**Aprobar se fue a la administración** (`/aprobaciones`): el monitor **observa**, y las pruebas de
la decisión viven ahora en `test_admin_usuarios.py`. Acá queda lo que el monitor sí hace: mostrar,
y proteger lo único que todavía cambia datos desde él —`/config`, que escribe secretos— con sesión,
rol y token CSRF.
"""
import threading
import urllib.error
import urllib.parse
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

from src.canales import monitor, sesion

# Roles de prueba: la tabla real no se toca. El monitor relee el rol en cada petición.
TABLA = {"jefa": "admin", "super": "supervisor", "profe": "lector", "vende": "user"}
# Quién sigue con la clave INICIAL (la misma para todo el grupo, escrita en /etc/tfc2.env).
SIN_ESTRENAR = {"nuevita"}


@pytest.fixture
def servidor(monkeypatch):
    llamadas = []
    monkeypatch.setattr(monitor, "COOKIE_SEGURA", False)      # el test habla HTTP, no HTTPS
    monkeypatch.setattr(monitor, "SESIONES", sesion.Sesiones("tfc2mon"))
    tabla = {**TABLA, "nuevita": "admin"}
    monkeypatch.setattr(monitor.usuarios, "verificar", lambda u, c: c == "clave-ok" and u in tabla)
    monkeypatch.setattr(sesion.usuarios, "listar",
                        lambda: [{"usuario": u, "rol": r, "debe_cambiar": 1 if u in SIN_ESTRENAR else 0}
                                 for u, r in tabla.items()])
    monkeypatch.setattr(monitor, "_pagina_panel",
                        lambda aviso="", usuario="", puede_accionar=True: f"panel {aviso}".encode())
    monkeypatch.setattr(monitor, "_pagina_config", lambda guardado=False: b"config")
    monkeypatch.setattr(monitor.ajustes, "set", lambda k, v: llamadas.append(("set", k)))
    monkeypatch.setattr(monitor.memoria, "registrar_evento", lambda *a, **k: None)
    srv = ThreadingHTTPServer(("127.0.0.1", 0), monitor.Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}", llamadas
    srv.shutdown()


def _pedir(url, datos=None, cookie=None, metodo=None):
    """Objetivo: hacer una petición y devolver (status, cuerpo, cookie que mande el servidor).
    Entradas: url (str), datos (dict|None) → POST, cookie (str|None), metodo (str|None).
    Salida: tupla (int, str, str|None)."""
    cuerpo = urllib.parse.urlencode(datos).encode() if datos is not None else None
    req = urllib.request.Request(url, data=cuerpo, method=metodo or ("POST" if datos is not None else "GET"))
    if cookie:
        req.add_header("Cookie", cookie)

    class _NoSigue(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None     # 303 no se sigue: queremos ver el redirect y su Set-Cookie

    op = urllib.request.build_opener(_NoSigue)
    try:
        with op.open(req, timeout=5) as r:
            return r.status, r.read().decode(), r.headers.get("Set-Cookie")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(), e.headers.get("Set-Cookie")


def _entrar(base, usuario="super", clave="clave-ok"):
    """Objetivo: iniciar sesión y devolver la cookie. Salida: str | None."""
    _, _, ck = _pedir(f"{base}/login", {"usuario": usuario, "clave": clave})
    return (ck or "").split(";")[0] or None


# --- autenticación ------------------------------------------------------------------------------
def test_sin_sesion_el_panel_manda_al_login(servidor):
    base, _ = servidor
    code, _, _ = _pedir(base + "/")
    assert code == 303


def test_la_clave_sale_de_la_tabla_de_usuarios(servidor):
    """Es el punto del cambio: no hay credencial propia del monitor; son los usuarios del sistema."""
    base, _ = servidor
    assert _entrar(base, "super", "la-que-no-es") is None
    assert _entrar(base, "super", "clave-ok")


def test_un_vendedor_entra_pero_no_pasa_del_403(servidor):
    """Autenticado no es autorizado: `user` (vendedor) no tiene nada que hacer en el monitor."""
    base, _ = servidor
    ck = _entrar(base, "vende")
    assert ck, "la clave es válida: la sesión se abre"
    code, cuerpo, _ = _pedir(base + "/", cookie=ck)
    assert code == 403 and "Sin permiso" in cuerpo
def test_quitarle_el_rol_corta_el_acceso_sin_esperar_la_sesion(servidor, monkeypatch):
    """El rol se relee en cada petición: degradar a alguien tiene efecto al instante."""
    base, _ = servidor
    ck = _entrar(base, "super")
    assert _pedir(base + "/", cookie=ck)[0] == 200
    monkeypatch.setattr(sesion.usuarios, "listar",
                        lambda: [{"usuario": "super", "rol": "user"}])
    assert _pedir(base + "/", cookie=ck)[0] == 403
def test_aprobar_ya_no_vive_en_el_monitor(servidor):
    """Quien tenga el formulario viejo cargado recibe un 410 que dice dónde está ahora, no un 404
    mudo ni —peor— una aprobación ejecutada desde el sitio equivocado."""
    base, llamadas = servidor
    code, cuerpo, _ = _pedir(base + "/aprobar", {"id": "7", "aprobado": "1", "csrf": monitor.CSRF},
                             cookie=_entrar(base, "jefa"))
    assert code == 410
    assert "administrasabores" in cuerpo and "aprobaciones" in cuerpo
    assert llamadas == []


def test_el_panel_muestra_los_pendientes_pero_no_los_decide(servidor, monkeypatch):
    """El monitor observa: la tabla de pendientes sigue, los botones no."""
    base, _ = servidor
    monkeypatch.undo()
    monkeypatch.setattr(monitor.usuarios, "verificar", lambda u, c: c == "clave-ok" and u in TABLA)
    monkeypatch.setattr(sesion.usuarios, "listar",
                        lambda: [{"usuario": u, "rol": r, "debe_cambiar": 0} for u, r in TABLA.items()])
    monkeypatch.setattr(monitor, "COOKIE_SEGURA", False)
    monkeypatch.setattr(monitor, "SESIONES", sesion.Sesiones("tfc2mon"))
    monkeypatch.setattr(monitor.memoria, "registrar_evento", lambda *a, **k: None)
    cuerpo = _pedir(base + "/", cookie=_entrar(base, "jefa"))[1]
    assert "Pedidos pendientes" in cuerpo
    assert "action=aprobar" not in cuerpo, "sin formulario de decision"
    assert "administrasabores.etmk.cl/aprobaciones" in cuerpo, "y dice donde se decide"
def test_salir_cierra_la_sesion(servidor):
    base, _ = servidor
    ck = _entrar(base, "jefa")
    assert _pedir(base + "/logout", {"csrf": monitor.CSRF}, cookie=ck)[0] == 303
    assert _pedir(base + "/", cookie=ck)[0] == 303, "la cookie ya no sirve"


def test_la_clave_inicial_compartida_no_abre_el_monitor(servidor):
    """El hueco que apareció al desplegar: `nuevita` es admin y su clave es CORRECTA, pero es la
    INICIAL, que es la misma para todo el grupo y vive en /etc/tfc2.env. El chat obliga a cambiarla
    antes de dejar entrar; acá no hay pantalla de cambio, así que la puerta se cierra y se dice
    dónde cambiarla. Si no, quien conozca esa clave entra como el admin que no la estrenó."""
    base, _ = servidor
    code, cuerpo, ck = _pedir(f"{base}/login", {"usuario": "nuevita", "clave": "clave-ok"})
    assert code == 403 and "Estrena tu clave" in cuerpo
    assert not (ck or "").startswith("tfc2mon="), "no se entrega cookie de sesion"


def test_resetear_la_clave_corta_el_acceso_de_una_sesion_viva(servidor, monkeypatch):
    """Si un admin resetea la clave de alguien, su sesión abierta deja de servir en la siguiente
    peticion: `debe_cambiar` se relee de la tabla, igual que el rol."""
    base, _ = servidor
    ck = _entrar(base, "jefa")
    assert _pedir(base + "/", cookie=ck)[0] == 200
    monkeypatch.setattr(sesion.usuarios, "listar",
                        lambda: [{"usuario": "jefa", "rol": "admin", "debe_cambiar": 1}])
    code, cuerpo, _ = _pedir(base + "/", cookie=ck)
    assert code == 403 and "Estrena tu clave" in cuerpo


# --- el rol de revisión: ver sin accionar -------------------------------------------------------
def test_un_lector_ve_el_monitor(servidor):
    """Los profesores tienen que poder recorrer el monitor para comprobar que el sistema funciona."""
    base, _ = servidor
    assert _pedir(base + "/", cookie=_entrar(base, "profe"))[0] == 200
def test_el_panel_de_un_lector_no_trae_botones_de_aprobar(servidor, monkeypatch):
    """Que el boton no este es parte del permiso: no se le ofrece algo que va a ser rechazado."""
    base, _ = servidor
    monkeypatch.undo()   # queremos el panel REAL, no el doble
    monkeypatch.setattr(monitor.usuarios, "verificar", lambda u, c: c == "clave-ok" and u in TABLA)
    monkeypatch.setattr(sesion.usuarios, "listar",
                        lambda: [{"usuario": u, "rol": r, "debe_cambiar": 0} for u, r in TABLA.items()])
    monkeypatch.setattr(monitor, "COOKIE_SEGURA", False)
    monkeypatch.setattr(monitor, "SESIONES", sesion.Sesiones("tfc2mon"))
    monkeypatch.setattr(monitor.memoria, "registrar_evento", lambda *a, **k: None)
    cuerpo_lector = _pedir(base + "/", cookie=_entrar(base, "profe"))[1]
    cuerpo_admin = _pedir(base + "/", cookie=_entrar(base, "jefa"))[1]
    assert "solo lectura" in cuerpo_lector.lower()
    assert "Configuracion" not in cuerpo_lector, "ni el enlace a los secretos"
    assert "Pedidos pendientes" in cuerpo_admin


def test_un_lector_si_puede_salir(servidor):
    """Cerrar su propia sesion no es accionar sobre el sistema."""
    base, _ = servidor
    ck = _entrar(base, "profe")
    assert _pedir(base + "/logout", {"csrf": monitor.CSRF}, cookie=ck)[0] == 303
    assert _pedir(base + "/", cookie=ck)[0] == 303

def test_el_monitor_ya_no_escribe_secretos(servidor):
    """Escribir secretos se fue a la administración, igual que aprobar: con esto el monitor deja de
    tener **ninguna** acción que cambie datos. Es lo que hace cierto llamarlo «de observación»."""
    base, llamadas = servidor
    ck = _entrar(base, "jefa")
    code, cuerpo, _ = _pedir(base + "/config", cookie=ck)
    assert code == 410 and "administrasabores" in cuerpo
    code2, _, _ = _pedir(base + "/config", {"api_key": "robada", "csrf": monitor.CSRF}, cookie=ck)
    assert code2 == 410
    assert llamadas == [], "no se guardó nada"


def test_un_lector_tampoco_llega_a_config(servidor):
    base, _ = servidor
    assert _pedir(base + "/config", cookie=_entrar(base, "profe"))[0] == 410
