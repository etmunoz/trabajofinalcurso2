# --8<-- encabezado-grupo
# Archivo: tests/test_monitor_csrf.py
# Objetivo: Pruebas offline del monitor: login por sesión con roles, token CSRF en todo POST y aprobador fijado por el servidor.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261130 2044
# Última modificación: 20261202
# --8<-- fin-encabezado-grupo

"""El monitor ya no usa Basic Auth: entra por **sesión**, con los usuarios de la única tabla del
proyecto, y solo los roles `admin` y `supervisor`. Sin token CSRF otro sitio podría aprobar pedidos
o cambiar secretos aprovechando la cookie, así que todo POST lo exige.

Y el supervisor que aprueba sale del **usuario conectado**, nunca del formulario: antes salía de
`SUPERVISOR_USUARIO`, lo que hacía que toda aprobación quedara a nombre de la misma persona sin
importar quién la hubiera hecho.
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
    monkeypatch.setattr(monitor, "_aprobar_via_gateway",
                        lambda idc, ok, sup: llamadas.append((idc, ok, sup)) or "ok")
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


def test_la_configuracion_de_secretos_es_solo_de_admin(servidor):
    """`/config` escribe GOOGLE_API_KEY, API_KEY y SMTP_PASS: un supervisor no debe tocarlas."""
    base, llamadas = servidor
    ck = _entrar(base, "super")
    assert _pedir(base + "/config", cookie=ck)[0] == 403
    assert _pedir(base + "/config", {"api_key": "robada", "csrf": monitor.CSRF}, cookie=ck)[0] == 403
    assert llamadas == []
    ck_admin = _entrar(base, "jefa")
    assert _pedir(base + "/config", cookie=ck_admin)[0] == 200


def test_quitarle_el_rol_corta_el_acceso_sin_esperar_la_sesion(servidor, monkeypatch):
    """El rol se relee en cada petición: degradar a alguien tiene efecto al instante."""
    base, _ = servidor
    ck = _entrar(base, "super")
    assert _pedir(base + "/", cookie=ck)[0] == 200
    monkeypatch.setattr(sesion.usuarios, "listar",
                        lambda: [{"usuario": "super", "rol": "user"}])
    assert _pedir(base + "/", cookie=ck)[0] == 403


# --- CSRF (la intención original de estas pruebas) ----------------------------------------------
@pytest.mark.parametrize(("ruta", "datos"), [
    ("/aprobar", {"id": "7", "aprobado": "1"}),
    ("/aprobar", {"id": "7", "aprobado": "1", "csrf": "adivinado"}),
    ("/config", {"api_key": "robada"}),
])
def test_post_sin_token_valido_es_403_y_no_ejecuta(servidor, ruta, datos):
    base, llamadas = servidor
    ck = _entrar(base, "jefa")
    assert _pedir(base + ruta, datos, cookie=ck)[0] == 403
    assert llamadas == []


def test_aprobador_lo_fija_el_servidor_no_el_formulario(servidor):
    """Aunque el formulario mande otro nombre, manda el de la sesión."""
    base, llamadas = servidor
    ck = _entrar(base, "super")
    code, _, _ = _pedir(base + "/aprobar",
                        {"id": "7", "aprobado": "1", "supervisor": "otro", "csrf": monitor.CSRF}, cookie=ck)
    assert code == 200
    assert llamadas == [("7", True, "super")]


def test_el_aprobador_es_quien_entro_no_una_variable_de_entorno(servidor):
    """Dos supervisores distintos dejan dos firmas distintas. Antes las dos decían lo mismo."""
    base, llamadas = servidor
    _pedir(base + "/aprobar", {"id": "7", "aprobado": "1", "csrf": monitor.CSRF}, cookie=_entrar(base, "super"))
    _pedir(base + "/aprobar", {"id": "8", "aprobado": "0", "csrf": monitor.CSRF}, cookie=_entrar(base, "jefa"))
    assert llamadas == [("7", True, "super"), ("8", False, "jefa")]


def test_un_pedido_sin_numero_no_aprueba(servidor):
    base, llamadas = servidor
    ck = _entrar(base, "super")
    assert _pedir(base + "/aprobar", {"id": "x", "aprobado": "1", "csrf": monitor.CSRF}, cookie=ck)[0] == 400
    assert llamadas == []


def test_config_con_token_guarda(servidor):
    base, llamadas = servidor
    ck = _entrar(base, "jefa")
    assert _pedir(base + "/config", {"api_key": "nueva", "csrf": monitor.CSRF}, cookie=ck)[0] == 200
    assert llamadas == [("set", "API_KEY")]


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


@pytest.mark.parametrize(("ruta", "datos"), [
    ("/aprobar", {"id": "7", "aprobado": "1"}),
    ("/config", {"api_key": "nueva"}),
])
def test_un_lector_no_puede_accionar_nada(servidor, ruta, datos):
    """Ve todo y no cambia nada: ni aprueba un pedido ni toca la configuracion. Con token CSRF
    valido, para que quede claro que lo que lo frena es el PERMISO y no el token."""
    base, llamadas = servidor
    ck = _entrar(base, "profe")
    code, cuerpo, _ = _pedir(base + ruta, {**datos, "csrf": monitor.CSRF}, cookie=ck)
    assert code == 403 and "solo lectura" in cuerpo.lower()
    assert llamadas == [], "no se ejecuto ninguna accion"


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
    assert "action=aprobar" not in cuerpo_lector
    assert "Configuracion" not in cuerpo_lector, "ni el enlace a los secretos"
    assert "action=aprobar" in cuerpo_admin or "sin pedidos pendientes" in cuerpo_admin


def test_un_lector_si_puede_salir(servidor):
    """Cerrar su propia sesion no es accionar sobre el sistema."""
    base, _ = servidor
    ck = _entrar(base, "profe")
    assert _pedir(base + "/logout", {"csrf": monitor.CSRF}, cookie=ck)[0] == 303
    assert _pedir(base + "/", cookie=ck)[0] == 303
