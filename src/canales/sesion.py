# --8<-- encabezado-grupo
# Archivo: src/canales/sesion.py
# Objetivo: Login por sesión compartido por los tres sitios, contra la ÚNICA tabla de usuarios.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261202
# Última modificación: 20261202
# --8<-- fin-encabezado-grupo

"""Autenticación por **sesión** para los tres sitios del proyecto.

Antes cada sitio se autenticaba a su manera: el chat (`:8821`) con usuarios individuales de la
tabla `usuarios`, y el monitor (`:8822`) y la administración (`:8823`) con **Basic Auth y una sola
credencial compartida** (`MONITOR_USER`/`MONITOR_PASS`) — la misma para los dos, porque
`ADMIN_USER`/`ADMIN_PASS` nunca se definieron. Eso tenía dos problemas: quien entraba al monitor
podía además hacer CRUD de usuarios y de la allowlist, y no quedaba registro de **quién** hizo qué.

Ahora los tres validan contra `src/config/usuarios.py`: **una sola tabla, un solo lugar donde dar
y quitar acceso**, y cada acción queda asociada a una persona.

**Las sesiones NO se comparten entre sitios, y está bien así:** son tres procesos distintos, cada
uno con su propio diccionario en memoria y su propia cookie. Lo compartido son las **credenciales
y los roles**, no el estado de la sesión. Entrar al monitor no te deja dentro de la administración.

**Qué puede hacer cada rol** (`usuarios.rol`). **Ver y accionar son permisos distintos**: un
revisor tiene que poder recorrer el sistema para comprobar que funciona, sin riesgo de cambiarlo.

    rol         chat   monitor   administracion
    admin       si     ver       ver + accionar + aprobar
    supervisor  si     ver       SOLO /aprobaciones
    lector      si     ver       ver                        <- profesores: miran, no accionan
    user        si     no        no

El monitor pasó a ser **solo de observación** (ADR-0005): aprobar es una acción sobre datos y vive
en la administración. Un supervisor entra ahí **únicamente** a `/aprobaciones`.

`lector` es `vendedor` en el dominio del catering: puede cotizar en el chat para probar el
sistema, pero no aprueba pedidos ni toca datos.
"""
from __future__ import annotations

import html
import secrets
import time

from src.config import usuarios

TTL = 8 * 3600          # caducidad de la sesión (8 h), como el sitio
MAX_FALLOS = 6
VENTANA_FALLOS = 300    # 5 min

# Intentos fallidos por usuario, compartidos por proceso. Frenan la fuerza bruta sin bloquear
# la cuenta: pasada la ventana, se olvida.
_INTENTOS: dict[str, list] = {}


def throttled(usuario: str) -> bool:
    """Objetivo: decir si un usuario está frenado por intentos fallidos.
    Entradas: usuario (str). Salida: bool."""
    rec = _INTENTOS.get(usuario)
    return bool(rec and rec[0] >= MAX_FALLOS and (time.time() - rec[1]) < VENTANA_FALLOS)


def fallo(usuario: str) -> None:
    """Objetivo: anotar un intento fallido. Entradas: usuario (str). Salida: None."""
    rec = _INTENTOS.get(usuario, [0, 0.0])
    if time.time() - rec[1] > VENTANA_FALLOS:
        rec = [0, time.time()]
    _INTENTOS[usuario] = [rec[0] + 1, time.time()]


def exito(usuario: str) -> None:
    """Objetivo: borrar los intentos fallidos tras entrar bien. Entradas: usuario (str)."""
    _INTENTOS.pop(usuario, None)


class Sesiones:
    """Sesiones de **un** sitio: su propia cookie y su propio almacén en memoria.

    En memoria a propósito: una sesión caída al reiniciar es un login de más, no un dato perdido.
    Lo que no puede perderse —usuarios, roles, claves— vive en PostgreSQL.
    """

    def __init__(self, cookie: str, ttl: int = TTL) -> None:
        """Entradas: cookie (str) nombre de la cookie del sitio; ttl (int) segundos."""
        self.cookie = cookie
        self.ttl = ttl
        self._datos: dict[str, dict] = {}

    def nueva(self, usuario: str) -> str:
        """Objetivo: abrir sesión. Entradas: usuario (str). Salida: str — el token."""
        tok = secrets.token_urlsafe(24)
        self._datos[tok] = {"usuario": usuario, "ts": time.time()}
        return tok

    def usuario(self, cabeceras) -> str | None:
        """Objetivo: resolver el usuario de la cookie, si la sesión vive.
        Entradas: cabeceras (objeto con .get('Cookie')). Salida: str | None."""
        for parte in (cabeceras.get("Cookie") or "").split(";"):
            if "=" in parte:
                k, v = parte.strip().split("=", 1)
                if k == self.cookie:
                    ses = self._datos.get(v)
                    if ses and (time.time() - ses["ts"]) < self.ttl:
                        return ses["usuario"]
        return None

    def cerrar(self, cabeceras) -> str | None:
        """Objetivo: cerrar la sesión de la cookie. Entradas: cabeceras. Salida: str | None — quién era."""
        for parte in (cabeceras.get("Cookie") or "").split(";"):
            if "=" in parte:
                k, v = parte.strip().split("=", 1)
                if k == self.cookie:
                    ses = self._datos.pop(v, None)
                    return ses["usuario"] if ses else None
        return None

    def set_cookie(self, tok: str, seguro: bool = True) -> str:
        """Objetivo: cabecera Set-Cookie de la sesión. `Secure` se omite solo en desarrollo
        (HTTP local), porque el navegador descarta una cookie Secure servida sin TLS.
        Entradas: tok (str), seguro (bool). Salida: str."""
        return f"{self.cookie}={tok}; Path=/; HttpOnly; SameSite=Lax" + ("; Secure" if seguro else "")

    def borrar_cookie(self, seguro: bool = True) -> str:
        """Objetivo: cabecera que caduca la cookie. Entradas: seguro (bool). Salida: str."""
        return f"{self.cookie}=; Path=/; Max-Age=0; HttpOnly; SameSite=Lax" + ("; Secure" if seguro else "")


# --- autorización -------------------------------------------------------------------------------
# Ver y accionar se separan a propósito: así un revisor recorre el sistema sin poder cambiarlo, y
# no hay que elegir entre "no le muestro nada" y "le doy todo".
ROLES_VER_MONITOR = ("admin", "supervisor", "lector")
ROLES_ACTUAR_MONITOR = ("admin", "supervisor")
ROLES_VER_ADMIN = ("admin", "lector")
ROLES_ACTUAR_ADMIN = ("admin",)
# Aprobar un pedido vive en la administración (es una acción sobre datos, no observación), pero no
# es un permiso de administrador: la propuesta §1.1 dice que aprobar descuentos del 10–20 % es lo
# propio del SUPERVISOR. Por eso tiene su propio rol, y por eso un supervisor entra a esa página
# sin que eso le abra el resto de la administración.
ROLES_APROBAR = ("admin", "supervisor")

# Nombres anteriores, conservados para no romper lo que los importe: son los de ACCIONAR, que es
# lo que significaban cuando ver y accionar eran lo mismo.
ROLES_MONITOR = ROLES_ACTUAR_MONITOR
ROLES_ADMIN = ROLES_ACTUAR_ADMIN


def autorizado(usuario: str, roles: tuple[str, ...]) -> bool:
    """Objetivo: decir si el usuario tiene uno de los roles pedidos **y ya estrenó su clave**.
    Se pregunta a la tabla en cada petición —no se confía en la cookie— para que quitarle el rol a
    alguien, o resetearle la clave, tenga efecto inmediato y no al vencer su sesión.
    Entradas: usuario (str), roles (tupla). Salida: bool."""
    if not usuario:
        return False
    for fila in usuarios.listar():
        if fila["usuario"] == usuario:
            # `debe_cambiar` abierto significa que la clave de la cuenta la eligió otra persona:
            # o es la inicial del grupo (/etc/tfc2.env), o la que un admin puso al crearla o
            # resetearla. En los dos casos hay alguien más que la conoce. El chat obliga a
            # cambiarla antes de dejar entrar; acá no hay pantalla de cambio, así que la puerta se
            # cierra y se explica a dónde ir (`pagina_estrena_tu_clave`). Si no, quien entregó la
            # clave podría entrar al monitor o a la administración haciéndose pasar por su dueño.
            if fila.get("debe_cambiar"):
                return False
            return fila["rol"] in roles
    return False


def debe_estrenar_clave(usuario: str) -> bool:
    """Objetivo: distinguir «no tienes permiso» de «todavía no estrenaste tu clave», para poder
    decirle a la persona qué hacer en vez de dejarla golpeando la puerta.
    Entradas: usuario (str). Salida: bool."""
    return any(f["usuario"] == usuario and f.get("debe_cambiar") for f in usuarios.listar())


# --- páginas ------------------------------------------------------------------------------------
ESTILO = """<style>
body{font-family:-apple-system,Segoe UI,Roboto,Arial,sans-serif;background:#0b0d13;color:#e8eaf0;display:grid;place-items:center;min-height:100vh;margin:0}
.card{background:#161922;border:1px solid rgba(255,255,255,.08);border-radius:16px;padding:28px;width:min(92vw,380px);box-shadow:0 20px 60px rgba(0,0,0,.5)}
h2{margin:0 0 4px;font-size:20px}.sub{color:#9aa3b6;font-size:13px;margin-bottom:12px}
label{display:block;font-size:13px;color:#9aa3b6;margin:12px 0 4px}
input{width:100%;box-sizing:border-box;padding:11px 13px;border-radius:10px;border:1px solid rgba(255,255,255,.12);background:rgba(255,255,255,.05);color:#e8eaf0;font-size:14px}
button{width:100%;margin-top:18px;padding:12px;border:0;border-radius:10px;background:linear-gradient(135deg,#7c5cff,#22d3ee);color:#fff;font-weight:700;font-size:15px;cursor:pointer}
.err{background:#3b1d22;color:#f8b4b4;border:1px solid #7f3f46;border-radius:8px;padding:8px 10px;font-size:13px;margin-top:12px}
table{width:100%;border-collapse:collapse;font-size:13px;margin-top:10px}th,td{border:1px solid rgba(255,255,255,.1);padding:6px 8px;text-align:left}a{color:#67e8f9}
</style>"""


def pagina_login(titulo: str, sitio: str, error: str = "", accion: str = "/login") -> bytes:
    """Objetivo: página de ingreso, igual en los tres sitios.
    Entradas: titulo (str) el <title>; sitio (str) el encabezado visible; error (str); accion (str).
    Salida: bytes — el HTML."""
    e = f'<div class="err">{html.escape(error)}</div>' if error else ""
    return ("<!doctype html><html lang=es><head><meta charset=utf-8>"
            '<meta name=viewport content="width=device-width,initial-scale=1"><title>'
            + html.escape(titulo) + "</title>" + ESTILO
            + f'</head><body><form class=card method=post action="{html.escape(accion)}">'
            + f"<h2>{html.escape(sitio)}</h2>"
            '<div class=sub>Inicia sesion con tu usuario del sistema.</div>'
            "<label>Usuario</label><input name=usuario autofocus autocomplete=username>"
            "<label>Clave</label><input name=clave type=password autocomplete=current-password>"
            + e + "<button type=submit>Entrar</button></form></body></html>").encode()


def pagina_estrena_tu_clave(usuario: str, sitio_chat: str = "https://sabores.etmk.cl") -> bytes:
    """Objetivo: decirle a quien sigue con la clave inicial que la cambie en el chat, que es donde
    está la pantalla de cambio, y por qué no se le deja pasar acá.
    Entradas: usuario (str), sitio_chat (str). Salida: bytes — el HTML."""
    return ("<!doctype html><html lang=es><head><meta charset=utf-8><title>Estrena tu clave</title>"
            + ESTILO + '</head><body><div class=card><h2>Primero estrena tu clave</h2>'
            f'<div class=sub>Tu usuario <b>{html.escape(usuario)}</b> todavia usa la <b>clave con '
            'la que se creo la cuenta</b>: la eligio otra persona, no tu.</div>'
            f'<div class=sub>Entra al chat en <a href="{html.escape(sitio_chat)}">{html.escape(sitio_chat)}</a>, '
            'define tu clave propia, y vuelve aca.</div>'
            '<div class=sub>No es un tramite: mientras no la cambies, quien te la entrego puede '
            'entrar como tu.</div>'
            '</div></body></html>').encode()


def pagina_solo_lectura(usuario: str, donde: str) -> bytes:
    """Objetivo: explicarle a un revisor por qué se le rechazó una acción, sin que parezca un error
    del sistema: su permiso es ver, y eso es deliberado.
    Entradas: usuario (str), donde (str) el sitio. Salida: bytes — el HTML."""
    return ("<!doctype html><html lang=es><head><meta charset=utf-8><title>Solo lectura</title>"
            + ESTILO + '</head><body><div class=card><h2>Permiso de solo lectura</h2>'
            f'<div class=sub>Tu usuario <b>{html.escape(usuario)}</b> puede <b>recorrer</b> '
            f'{html.escape(donde)} completo, pero no ejecutar acciones que cambien datos.</div>'
            '<div class=sub>No es un error: es el permiso con el que se te dio acceso, para que '
            'puedas revisar el sistema sin riesgo de modificarlo.</div>'
            '<div class=sub><a href="/">Volver</a></div>'
            "</div></body></html>").encode()


def pagina_sin_permiso(usuario: str, que: str) -> bytes:
    """Objetivo: decir que entró bien pero no le alcanza el rol, sin filtrar qué hay dentro.
    Entradas: usuario (str), que (str) nombre del sitio. Salida: bytes — el HTML."""
    return ("<!doctype html><html lang=es><head><meta charset=utf-8><title>Sin permiso</title>"
            + ESTILO + '</head><body><div class=card><h2>Sin permiso</h2>'
            f'<div class=sub>Tu usuario <b>{html.escape(usuario)}</b> no tiene acceso a {html.escape(que)}.</div>'
            '<div class=sub>Si deberia tenerlo, pidele al administrador que te cambie el rol.</div>'
            '<form method=post action="/logout"><button>Salir</button></form>'
            "</div></body></html>").encode()
