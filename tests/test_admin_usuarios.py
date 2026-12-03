# --8<-- encabezado-grupo
# Archivo: tests/test_admin_usuarios.py
# Objetivo: Pruebas de la app de administración: sesión solo-admin, CSRF y el módulo de usuarios con sus guardas.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261202
# Última modificación: 20261203
# --8<-- fin-encabezado-grupo

"""La app de administración (`:8823`) **no tenía pruebas** y acaba de cambiar de autenticación: de
Basic Auth con la credencial del monitor a **sesión contra la única tabla de usuarios**, solo rol
`admin`. Dos cosas que había que cubrir sí o sí:

1. **CSRF.** Con Basic Auth ya era necesario; con cookie de sesión es imprescindible, porque el
   navegador la adjunta sola en una petición de otro sitio. Esta app hace CRUD de usuarios, de la
   allowlist del correo y del catálogo: un POST ajeno que pase sería grave.
2. **Las guardas del módulo de usuarios.** Nada debe poder dejar la administración sin ningún
   admin, ni dejar que alguien se borre a sí mismo: desde la web eso es irreversible.

Sin red y sin tocar la tabla real: `usuarios` se sustituye por un doble en memoria.
"""
import threading
import urllib.error
import urllib.parse
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

from src.canales import admin, sesion


class TablaFalsa:
    """Doble en memoria de `src.config.usuarios`, con la misma superficie que usa la app."""

    ROLES = ("admin", "supervisor", "lector", "user")

    def __init__(self, filas):
        self.filas = dict(filas)          # usuario -> rol
        self.claves = {u: "clave-ok" for u in filas}
        self.cambiar = dict.fromkeys(filas, 0)

    def listar(self):
        return [{"usuario": u, "rol": r, "debe_cambiar": self.cambiar.get(u, 0), "ts": "2026-12-02T10:00:00"}
                for u, r in sorted(self.filas.items())]

    def debe_cambiar(self, u):
        return bool(self.cambiar.get(u))

    def verificar(self, u, c):
        return u in self.claves and c == self.claves[u]

    def existe(self, u):
        return u in self.filas

    def admins(self):
        return sorted(u for u, r in self.filas.items() if r == "admin")

    def crear(self, u, c, rol="user", debe_cambiar=1):
        self.filas[u] = rol; self.claves[u] = c; self.cambiar[u] = debe_cambiar

    def cambiar_rol(self, u, rol):
        if rol not in self.ROLES or u not in self.filas:
            return False
        self.filas[u] = rol
        return True

    def eliminar(self, u):
        return self.filas.pop(u, None) is not None

    def resetear_clave(self, u, nueva):
        if u not in self.filas or len(nueva or "") < 6:
            return False
        self.claves[u] = nueva; self.cambiar[u] = 1
        return True


@pytest.fixture
def servidor(monkeypatch):
    tabla = TablaFalsa({"jefa": "admin", "otroadmin": "admin", "super": "supervisor",
                        "profe": "lector", "vende": "user"})
    monkeypatch.setattr(admin, "COOKIE_SEGURA", False)
    monkeypatch.setattr(admin, "SESIONES", sesion.Sesiones("tfc2adm"))
    monkeypatch.setattr(admin, "usuarios", tabla)
    monkeypatch.setattr(sesion, "usuarios", tabla)
    monkeypatch.setattr(admin, "_vista_inicio", lambda: "inicio")
    srv = ThreadingHTTPServer(("127.0.0.1", 0), admin.Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}", tabla
    srv.shutdown()


def _pedir(url, datos=None, cookie=None):
    cuerpo = urllib.parse.urlencode(datos).encode() if datos is not None else None
    req = urllib.request.Request(url, data=cuerpo, method="POST" if datos is not None else "GET")
    if cookie:
        req.add_header("Cookie", cookie)

    class _NoSigue(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None

    def _destino(cab):
        """El mensaje del redirect viene percent-encoded; se devuelve legible para las aserciones."""
        return urllib.parse.unquote(cab.get("Location") or "")

    try:
        with urllib.request.build_opener(_NoSigue).open(req, timeout=5) as r:
            return r.status, r.read().decode(), _destino(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(), _destino(e.headers)


def _entrar(base, usuario="jefa", clave="clave-ok"):
    cuerpo = urllib.parse.urlencode({"usuario": usuario, "clave": clave}).encode()
    req = urllib.request.Request(base + "/login", data=cuerpo, method="POST")

    class _NoSigue(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None

    try:
        with urllib.request.build_opener(_NoSigue).open(req, timeout=5) as r:
            ck = r.headers.get("Set-Cookie")
    except urllib.error.HTTPError as e:
        ck = e.headers.get("Set-Cookie")
    return (ck or "").split(";")[0] or None


def _accion(base, ruta, datos, cookie, con_token=True):
    d = dict(datos)
    if con_token:
        d["csrf"] = admin.CSRF
    return _pedir(base + ruta, d, cookie=cookie)


# --- autenticación y autorización ---------------------------------------------------------------
def test_sin_sesion_manda_al_login(servidor):
    base, _ = servidor
    assert _pedir(base + "/usuarios")[0] == 303


def test_solo_admin_entra_a_la_administracion(servidor):
    """El supervisor puede ver el monitor, pero no hacer CRUD de usuarios ni de la allowlist.
    Antes compartían credencial y eso no se podía distinguir."""
    base, _ = servidor
    code, cuerpo, _ = _pedir(base + "/usuarios", cookie=_entrar(base, "super"))
    assert code == 403 and "Sin permiso" in cuerpo
    assert _pedir(base + "/usuarios", cookie=_entrar(base, "jefa"))[0] == 200


def test_la_clave_sale_de_la_tabla_no_del_entorno(servidor):
    base, _ = servidor
    assert _entrar(base, "jefa", "la-que-no-es") is None
    assert _entrar(base, "jefa", "clave-ok")


# --- CSRF ---------------------------------------------------------------------------------------
@pytest.mark.parametrize(("ruta", "datos"), [
    ("/usuarios/add", {"usuario": "colado", "clave": "123456", "rol": "admin"}),
    ("/usuarios/baja", {"usuario": "super"}),
    ("/usuarios/rol", {"usuario": "vende", "rol": "admin"}),
    ("/usuarios/reset", {"usuario": "vende", "clave": "123456"}),
])
def test_un_post_sin_token_no_ejecuta_nada(servidor, ruta, datos):
    """El riesgo real: otro sitio enviando el formulario con la cookie del admin puesta."""
    base, tabla = servidor
    antes = tabla.listar()
    code, cuerpo, _ = _accion(base, ruta, datos, _entrar(base, "jefa"), con_token=False)
    assert code == 403 and "vencio" in cuerpo
    assert tabla.listar() == antes, "la tabla no debe haber cambiado"


# --- el módulo de usuarios ----------------------------------------------------------------------
def test_crear_usuario_con_su_rol(servidor):
    base, tabla = servidor
    _accion(base, "/usuarios/add", {"usuario": "nuevo", "clave": "123456", "rol": "supervisor"}, _entrar(base))
    assert tabla.filas["nuevo"] == "supervisor"
    assert tabla.cambiar["nuevo"] == 1, "debe cambiar la clave en su primer ingreso"


def test_no_se_pisa_la_clave_de_un_usuario_que_ya_existe(servidor):
    """`crear()` hace UPSERT: sin esta guarda, dar de alta un nombre repetido le cambia la clave."""
    base, tabla = servidor
    _, _, destino = _accion(base, "/usuarios/add", {"usuario": "vende", "clave": "otra", "rol": "user"}, _entrar(base))
    assert "ya existe" in (destino or "")
    assert tabla.claves["vende"] == "clave-ok", "la clave del usuario existente sigue intacta"


def test_un_rol_inventado_se_rechaza(servidor):
    base, tabla = servidor
    _accion(base, "/usuarios/rol", {"usuario": "vende", "rol": "dueño"}, _entrar(base))
    assert tabla.filas["vende"] == "user"


def test_cambiar_rol_y_dar_de_baja(servidor):
    base, tabla = servidor
    ck = _entrar(base)
    _accion(base, "/usuarios/rol", {"usuario": "vende", "rol": "supervisor"}, ck)
    assert tabla.filas["vende"] == "supervisor"
    _accion(base, "/usuarios/baja", {"usuario": "vende"}, ck)
    assert "vende" not in tabla.filas


def test_nadie_se_da_de_baja_a_si_mismo(servidor):
    """Desde la web no habría vuelta atrás."""
    base, tabla = servidor
    _, _, destino = _accion(base, "/usuarios/baja", {"usuario": "jefa"}, _entrar(base, "jefa"))
    assert "ti mismo" in (destino or "")
    assert "jefa" in tabla.filas


def test_el_ultimo_admin_no_se_puede_degradar_ni_borrar(servidor):
    """La guarda que importa: dejar la administración sin ningún admin es irreversible por web."""
    base, tabla = servidor
    ck = _entrar(base, "jefa")
    _accion(base, "/usuarios/baja", {"usuario": "otroadmin"}, ck)      # quedan: jefa
    assert tabla.admins() == ["jefa"]
    _, _, d1 = _accion(base, "/usuarios/rol", {"usuario": "jefa", "rol": "user"}, ck)
    assert "ningun administrador" in (d1 or "")
    assert tabla.filas["jefa"] == "admin", "sigue siendo admin"


def test_resetear_exige_clave_de_al_menos_seis(servidor):
    base, tabla = servidor
    _accion(base, "/usuarios/reset", {"usuario": "vende", "clave": "123"}, _entrar(base))
    assert tabla.claves["vende"] == "clave-ok"
    _accion(base, "/usuarios/reset", {"usuario": "vende", "clave": "123456"}, _entrar(base))
    assert tabla.claves["vende"] == "123456" and tabla.cambiar["vende"] == 1


def test_degradar_a_alguien_le_corta_el_acceso_al_instante(servidor):
    """El rol se relee en cada petición: no hay que esperar a que caduque la sesión."""
    base, tabla = servidor
    ck = _entrar(base, "otroadmin")
    assert _pedir(base + "/usuarios", cookie=ck)[0] == 200
    tabla.cambiar_rol("otroadmin", "user")
    assert _pedir(base + "/usuarios", cookie=ck)[0] == 403


def test_salir_cierra_la_sesion(servidor):
    base, _ = servidor
    ck = _entrar(base, "jefa")
    assert _accion(base, "/logout", {}, ck)[0] == 303
    assert _pedir(base + "/usuarios", cookie=ck)[0] == 303


def test_la_clave_inicial_compartida_no_abre_la_administracion(servidor):
    """El hueco que apareció al desplegar. La clave es correcta y el rol alcanza, pero es la
    INICIAL —la misma para todo el grupo— y esta app hace CRUD de usuarios, allowlist y catalogo."""
    base, tabla = servidor
    tabla.crear("recien", "inicial-compartida", rol="admin", debe_cambiar=1)
    code, cuerpo, _ = _pedir(base + "/login", {"usuario": "recien", "clave": "inicial-compartida"})
    assert code == 403 and "Estrena tu clave" in cuerpo
    assert _pedir(base + "/usuarios")[0] == 303, "sigue sin sesion"


def test_resetear_la_clave_corta_la_sesion_viva(servidor):
    """Un reset deja la cuenta con clave inicial: su sesion abierta deja de servir en la siguiente
    peticion, sin esperar a que caduque."""
    base, tabla = servidor
    ck = _entrar(base, "jefa")
    assert _pedir(base + "/usuarios", cookie=ck)[0] == 200
    tabla.cambiar["jefa"] = 1
    code, cuerpo, _ = _pedir(base + "/usuarios", cookie=ck)
    assert code == 403 and "Estrena tu clave" in cuerpo


# --- el rol de revisión: ver sin accionar -------------------------------------------------------
def test_un_lector_ve_la_administracion(servidor):
    """Los profesores tienen que poder recorrer la administracion para ver qué se construyó:
    usuarios, allowlist, catálogo. Antes la única opción era darles permiso de cambiarlo todo."""
    base, _ = servidor
    ck = _entrar(base, "profe")
    code, cuerpo, _ = _pedir(base + "/usuarios", cookie=ck)
    assert code == 200
    assert "solo lectura" in cuerpo.lower()


def test_un_lector_ve_la_tabla_pero_no_sus_formularios(servidor):
    """Que los formularios no esten es parte del permiso, no decoracion."""
    base, _ = servidor
    cuerpo = _pedir(base + "/usuarios", cookie=_entrar(base, "profe"))[1]
    assert "vende" in cuerpo, "ve los usuarios"
    assert "method=post action='/usuarios/add'" not in cuerpo
    assert "method=post action='/usuarios/baja'" not in cuerpo
    assert "method=post action='/usuarios/rol'" not in cuerpo


@pytest.mark.parametrize(("ruta", "datos"), [
    ("/usuarios/add", {"usuario": "colado", "clave": "123456", "rol": "admin"}),
    ("/usuarios/baja", {"usuario": "vende"}),
    ("/usuarios/rol", {"usuario": "vende", "rol": "admin"}),
    ("/usuarios/reset", {"usuario": "vende", "clave": "123456"}),
    ("/destinatarios/add", {"correo": "x@y.cl", "nombre": "x"}),
    ("/config/set", {"clave": "API_KEY", "valor": "robada"}),
])
def test_un_lector_no_cambia_nada_aunque_mande_el_formulario(servidor, ruta, datos):
    """Con token CSRF válido: lo que lo frena es el PERMISO, no el token. Un revisor curioso que
    arme el POST a mano tampoco cambia nada."""
    base, tabla = servidor
    antes = tabla.listar()
    code, cuerpo, _ = _accion(base, ruta, datos, _entrar(base, "profe"))
    assert code == 403 and "solo lectura" in cuerpo.lower()
    assert tabla.listar() == antes


def test_un_lector_si_puede_salir(servidor):
    base, _ = servidor
    assert _accion(base, "/logout", {}, _entrar(base, "profe"))[0] == 303


def test_un_user_comun_sigue_sin_ver_la_administracion(servidor):
    """El rol de revision es un permiso nuevo, no una puerta abierta para todos."""
    base, _ = servidor
    code, cuerpo, _ = _pedir(base + "/usuarios", cookie=_entrar(base, "vende"))
    assert code == 403 and "Sin permiso" in cuerpo


# --- las aprobaciones, que llegaron desde el monitor --------------------------------------------
@pytest.fixture
def decisiones(monkeypatch):
    """Doble del gateway: registra la decisión en vez de enviarla."""
    vistas = []
    monkeypatch.setattr(admin, "_aprobar_via_gateway",
                        lambda idc, ok, quien: vistas.append((idc, ok, quien)) or f"Pedido {idc}: ok")
    monkeypatch.setattr(admin, "_vista_aprobaciones",
                        lambda quien="", puede=True: f"pendientes · {quien} · puede={puede}")
    return vistas


def test_un_supervisor_entra_a_aprobaciones_pero_a_nada_mas(servidor, decisiones):
    """El punto del cambio: aprobar vive en la administración, pero NO es permiso de administrador.
    La propuesta §1.1 dice que aprobar descuentos del 10–20 % es lo propio del supervisor."""
    base, _ = servidor
    ck = _entrar(base, "super")
    code, cuerpo, _ = _pedir(base + "/aprobaciones", cookie=ck)
    assert code == 200 and "puede=True" in cuerpo
    assert _pedir(base + "/usuarios", cookie=ck)[0] == 403, "y el resto sigue cerrado"
    assert _pedir(base + "/config", cookie=ck)[0] == 403


def test_un_supervisor_decide_y_queda_a_su_nombre(servidor, decisiones):
    """Quien decide es el usuario CONECTADO, fijado por el servidor: nunca el formulario."""
    base, _ = servidor
    _accion(base, "/aprobaciones/decidir", {"id": "7", "aprobado": "1", "quien": "otro"},
            _entrar(base, "super"))
    assert decisiones == [("7", True, "super")]


def test_el_admin_tambien_aprueba(servidor, decisiones):
    base, _ = servidor
    _accion(base, "/aprobaciones/decidir", {"id": "9", "aprobado": "0"}, _entrar(base, "jefa"))
    assert decisiones == [("9", False, "jefa")]


def test_un_lector_ve_las_aprobaciones_y_no_decide(servidor, decisiones):
    """Un revisor tiene que poder ver que el control humano existe, sin poder usarlo."""
    base, _ = servidor
    ck = _entrar(base, "profe")
    code, cuerpo, _ = _pedir(base + "/aprobaciones", cookie=ck)
    assert code == 200 and "puede=False" in cuerpo
    code2, cuerpo2, _ = _accion(base, "/aprobaciones/decidir", {"id": "7", "aprobado": "1"}, ck)
    assert code2 == 403 and "solo lectura" in cuerpo2.lower()
    assert decisiones == []


def test_un_vendedor_no_ve_las_aprobaciones(servidor, decisiones):
    base, _ = servidor
    assert _pedir(base + "/aprobaciones", cookie=_entrar(base, "vende"))[0] == 403


def test_decidir_sin_token_csrf_no_ejecuta(servidor, decisiones):
    base, _ = servidor
    code, _, _ = _accion(base, "/aprobaciones/decidir", {"id": "7", "aprobado": "1"},
                         _entrar(base, "super"), con_token=False)
    assert code == 403 and decisiones == []


def test_un_pedido_sin_numero_no_se_decide(servidor, decisiones):
    base, _ = servidor
    _, _, destino = _accion(base, "/aprobaciones/decidir", {"id": "x", "aprobado": "1"},
                            _entrar(base, "super"))
    assert "Falta el N" in (destino or "")
    assert decisiones == []


# --- enmascarado y rotación de secretos ---------------------------------------------------------
@pytest.mark.parametrize(("clave", "valor"), [
    ("REDIS_URL", "redis://default:<CLAVE-REDACTADA>@nut-milk-xenic-58289.db.redis.io:10484"),
    ("PG_DSN", "postgresql://tfc2:secreta@localhost:5432/tfc2"),
    ("CUALQUIER_COSA", "amqp://u:p@host:5672/"),
])
def test_una_url_con_credencial_nunca_se_muestra(clave, valor):
    """REGRESIÓN. Se enmascaraba por NOMBRE de clave, y `REDIS_URL` no contiene ninguna palabra
    sospechosa — así que la contraseña del Redis quedó a la vista en la pantalla de configuración.
    Ahora se mira también el valor: una URL con credenciales embebidas **es** la credencial."""
    salida = admin._mask(clave, valor)
    assert "•••" in salida
    for trozo in valor.split("@")[0].split(":")[-1:]:
        assert trozo not in salida, "la contraseña no puede aparecer"


@pytest.mark.parametrize(("clave", "valor"), [
    ("API_BASE", "http://127.0.0.1:8820"),
    ("MODELO", "gemini-3.5-flash"),
    ("REDIS_INDEX", "tfc2_catering_rag"),
])
def test_lo_que_no_es_secreto_se_sigue_viendo(clave, valor):
    """Enmascarar de más también es un defecto: una URL sin credenciales hay que poder leerla."""
    assert admin._mask(clave, valor) == valor


def test_rotar_secretos_ofrece_los_conocidos_sin_mostrarlos():
    html = admin._vista_rotar_secretos()
    for clave, _, _ in admin._ROTABLES:
        assert clave in html
    assert html.count("type=password") == len(admin._ROTABLES), "ningún campo en texto plano"
    assert "redis://" not in html, "no se filtra el valor actual"


def test_un_lector_no_puede_rotar_nada():
    assert admin._vista_rotar_secretos(solo_lectura=True).count("method=post") == 0
