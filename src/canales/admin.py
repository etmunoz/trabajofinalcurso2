# --8<-- encabezado-grupo
# Archivo: src/canales/admin.py
# Objetivo: App de administración (CRUD) de los datos configurables: allowlist, usuarios, config, perfiles, catálogo.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261128
# Última modificación: 20261203
# --8<-- fin-encabezado-grupo
"""Backoffice de **administración** (stdlib http.server, Basic Auth) para editar/borrar/cambiar los
datos configurables del sistema, vía la **misma capa de datos** que usa la app (así la migración a
PostgreSQL del Hito 2 no obliga a tocar esta app):

- **Allowlist (destinatarios):** listar · agregar · dar de baja  (src/memoria/bd.py)
- **Usuarios (login):** listar · crear · cambiar rol · resetear clave · dar de baja  (src/config/usuarios.py)
- **Config (almacén de ajustes):** listar · fijar/editar         (src/config/ajustes.py)
- **Perfiles:** ver · editar (nombre/idioma/saludo)              (src/memoria/bd.py)
- **Catálogo (3 cocinas):** listar · crear/editar · borrar        (src/catalogo/bd_catalogo.py)
  (recetas, ingredientes y los ítems de cada receta; lo que se edita aquí lo ve el agente
  `cocinachilena`, que delega en el mismo catálogo.)

Auth: `ADMIN_USER`/`ADMIN_PASS`; si no están, usa `MONITOR_USER`/`MONITOR_PASS` (credenciales del
monitor, por pedido). Escucha en `ADMIN_HOST:ADMIN_PORT` (def. 127.0.0.1:8823), solo tras el proxy HTTPS.
"""
from __future__ import annotations

import hmac
import html
import os
import re
import secrets
import sys
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# Permite `python src/canales/admin.py`: el root del repo debe estar en sys.path para importar `src.*`.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from dotenv import load_dotenv  # noqa: E402

from src.canales import sesion
from src.config import version

# Congelada al importar: es la versión del código que este proceso tiene cargado, no la que
# diga el archivo. Si se despliega sin reiniciar, la diferencia es justo lo que hay que ver.
_VERSION = version.desplegada()  # noqa: E402
from src.observabilidad import traza  # noqa: E402
from src.config import usuarios  # noqa: E402

load_dotenv()

HOST = os.environ.get("ADMIN_HOST", "127.0.0.1")
PORT = int(os.environ.get("ADMIN_PORT", "8823"))
# Sin credenciales propias: entra por sesión, con los usuarios del sistema, y SOLO rol admin.
# Antes era Basic Auth con la credencial del monitor, así que quien veía el panel de operación
# podía además hacer CRUD de usuarios, allowlist y catálogo. Ahora son permisos distintos.
COOKIE_SEGURA = os.environ.get("COOKIE_SEGURA", "1") != "0"
SESIONES = sesion.Sesiones("tfc2adm")
# Con cookie de sesión, cualquier sitio podría enviar un POST y el navegador adjuntaría la cookie:
# todo POST exige este token, que solo ve quien cargó la página. Un token por proceso.
CSRF = secrets.token_urlsafe(32)


def _campo_csrf() -> str:
    """Objetivo: input oculto con el token CSRF. Salida: str — el HTML del campo."""
    return f"<input type=hidden name=csrf value={CSRF}>"


def _csrf_ok(f: dict) -> bool:
    """Objetivo: validar el token de un POST. Entradas: f (dict) formulario. Salida: bool."""
    return hmac.compare_digest((f.get("csrf") or "").encode(), CSRF.encode())

# Enmascarar por NOMBRE de clave no alcanza: `REDIS_URL` no contiene ninguna de estas palabras y
# su valor lleva la contraseña embebida (`redis://user:clave@host`). Pasó: la clave del Redis quedó
# a la vista en la pantalla de configuración. Por eso se mira también el VALOR (`_valor_sensible`).
_SECRETO = ("key", "pass", "token", "secret", "dsn", "clave", "url", "credencial", "auth")
# Qué significa cada rol en el dominio del catering (PROPUESTA §1.1). `rol_de()` lo resuelve así:
# admin y supervisor -> supervisor; cualquier otro -> vendedor (mínimo privilegio).
_DOMINIO = {"admin": "supervisor + administracion", "supervisor": "supervisor",
            "lector": "revision: ve, no acciona", "user": "vendedor"}


def _es_secreto(clave: str) -> bool:
    """Objetivo: decir si el NOMBRE de la clave delata un secreto.
    Entradas: clave (str). Salida: bool."""
    c = clave.lower()
    return any(s in c for s in _SECRETO)


def _valor_sensible(valor: str) -> bool:
    """Objetivo: decir si el VALOR parece llevar una credencial, sin importar cómo se llame.

    Existe porque mirar solo el nombre deja pasar lo peor: una URL de conexión
    (`redis://user:clave@host`, `postgresql://…`) no contiene la palabra «clave» y sin embargo **es**
    la clave. Se enmascara cualquier URL con credenciales embebidas.

    Entradas: valor (str). Salida: bool."""
    v = (valor or "").strip()
    return bool(re.match(r"^[a-z][a-z0-9+.-]*://[^/@\s]+:[^/@\s]+@", v, re.I))


def _mask(clave: str, valor: str) -> str:
    """Objetivo: mostrar un valor sin revelar un secreto.
    Entradas: clave (str), valor (str). Salida: str — HTML ya escapado."""
    v = valor or ""
    if not v:
        return ""
    if _es_secreto(clave) or _valor_sensible(v):
        return f"••• ({len(v)} car.)"
    return html.escape(v)


_ESTILO = """<style>
body{font-family:system-ui,Segoe UI,Roboto,Arial,sans-serif;margin:0;background:#0f1420;color:#e6e9ef}
header{background:#161c2b;padding:14px 20px;border-bottom:1px solid #26304a}
h1{font-size:18px;margin:0}
nav{padding:10px 20px;background:#131a28;border-bottom:1px solid #26304a}
nav a{color:#8ab4ff;margin-right:16px;text-decoration:none;font-size:14px}
main{padding:20px;max-width:1000px}
h2{font-size:16px;border-bottom:1px solid #26304a;padding-bottom:6px;margin-top:28px}
table{border-collapse:collapse;width:100%;margin:10px 0;font-size:13.5px}
th,td{border:1px solid #26304a;padding:7px 9px;text-align:left}
th{background:#1a2234}
form.inline{display:inline}
input,select{background:#0c111c;color:#e6e9ef;border:1px solid #2b3550;border-radius:6px;padding:6px 8px;font-size:13px}
button{background:#2f6bff;color:#fff;border:0;border-radius:6px;padding:7px 12px;font-size:13px;cursor:pointer}
button.danger{background:#b4343d}
.row{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:10px 0}
.msg{background:#13351f;border:1px solid #1f7a3f;padding:8px 12px;border-radius:8px;margin:10px 0}
.hint{color:#9aa3b6;font-size:12.5px}
</style>"""

def _nav(quien: str = "", solo_lectura: bool = False, solo_aprobar: bool = False) -> str:
    """Objetivo: barra de navegación, con quién está conectado y el botón de salir.
    Entradas: quien (str) usuario conectado. Salida: str — el HTML."""
    marca = ' <b>(solo lectura)</b>' if solo_lectura else ""
    salir = (f'<form class=inline method=post action="/logout" style="margin-left:auto">{_campo_csrf()}'
             f'<span class=hint>sesion: <b>{html.escape(quien)}</b>{marca}</span> '
             f'<button>Salir</button></form>') if quien else ""
    if solo_aprobar:
        # Un supervisor entra solo a aprobar: no se le ofrecen secciones que va a recibir con 403.
        return ('<nav style="display:flex;align-items:center;gap:10px">'
                '<a href="/aprobaciones">Aprobaciones</a>' + salir + '</nav>')
    return ('<nav style="display:flex;align-items:center;gap:10px"><a href="/">Inicio</a>'
            '<a href="/aprobaciones">Aprobaciones</a>'
            '<a href="/destinatarios">Allowlist</a><a href="/usuarios">Usuarios</a>'
            '<a href="/config">Config</a><a href="/perfiles">Perfiles</a>'
            '<a href="/catalogo">Catálogo</a>' + salir + '</nav>')


def _pagina(titulo: str, cuerpo: str, msg: str = "", quien: str = "", solo_lectura: bool = False,
            solo_aprobar: bool = False) -> bytes:
    aviso = f'<div class="msg">{html.escape(msg)}</div>' if msg else ""
    if solo_lectura:
        aviso += ('<div class="msg" style="background:#1d2740;border-color:#2b3550">Permiso de '
                  '<b>solo lectura</b>: puedes recorrer todo, y los formularios no estan disponibles. '
                  'Es el permiso de revision, no un error.</div>')
    doc = (f"<!doctype html><html lang=es><head><meta charset=utf-8>"
           f"<meta name=viewport content='width=device-width,initial-scale=1'>"
           f"<title>Administración · Sabores de Chile</title>{_ESTILO}</head><body>"
           f"<header><h1>Administración · Catering Sabores de Chile</h1></header>{_nav(quien, solo_lectura, solo_aprobar)}"
           f"<main>{aviso}<h2>{html.escape(titulo)}</h2>{cuerpo}</main>"
           f'<p style="text-align:center;font-size:11.5px;opacity:.45;margin:18px 0 8px">'
           f'versión <code>{html.escape(_VERSION)}</code></p></body></html>')
    return doc.encode("utf-8")


# ---- vistas ----
def _vista_inicio() -> str:
    from src.catalogo import datos  # noqa: PLC0415
    r = datos.resumen()
    return (f"<p class=hint>Panel de administración de los datos configurables. Todo se guarda por la "
            f"misma capa de datos de la app.</p>"
            f"<ul><li><b>Catálogo:</b> {r['ingredientes']} ingredientes · {r['recetas']} recetas "
            f"({', '.join(f'{k}: {v}' for k,v in r['por_cocina'].items())})</li>"
            f"<li><a href='/destinatarios'>Allowlist de correo</a> · "
            f"<a href='/usuarios'>Usuarios</a> · <a href='/config'>Config</a> · "
            f"<a href='/perfiles'>Perfiles</a></li></ul>")


def _vista_destinatarios() -> str:
    from src.memoria import bd  # noqa: PLC0415
    filas = bd.listar_destinatarios(solo_activos=False)
    tr = "".join(
        f"<tr><td>{html.escape(d['correo'])}</td><td>{html.escape(d.get('nombre') or '')}</td>"
        f"<td>{'sí' if d.get('activo') else 'no'}</td>"
        f"<td><form class=inline method=post action='/destinatarios/baja'>{_campo_csrf()}"
        f"<input type=hidden name=correo value='{html.escape(d['correo'])}'>"
        f"<button class=danger>Dar de baja</button></form></td></tr>"
        for d in filas)
    return (f"<form class=row method=post action='/destinatarios/add'>{_campo_csrf()}"
            f"<input name=correo placeholder='correo@dominio.cl' required>"
            f"<input name=nombre placeholder='nombre (opcional)'>"
            f"<button>Agregar a la allowlist</button></form>"
            f"<table><tr><th>Correo</th><th>Nombre</th><th>Activo</th><th>Acción</th></tr>{tr}</table>")


def _aprobar_via_gateway(idc: str, aprobado: bool, quien: str) -> str:
    """Objetivo: enviar la decisión humana al gateway (`POST /aprobar`), con la API_KEY del servidor
    y el usuario CONECTADO como aprobador — nunca uno que venga del formulario.
    Entradas: idc (str) N° de cotización; aprobado (bool); quien (str) el usuario de la sesión.
    Salida: str — el mensaje para el redirect."""
    import json  # noqa: PLC0415
    import urllib.error  # noqa: PLC0415
    import urllib.request  # noqa: PLC0415

    api = os.environ.get("API_BASE", "http://127.0.0.1:8820").rstrip("/")
    req = urllib.request.Request(
        f"{api}/aprobar", method="POST",
        data=json.dumps({"id_cotizacion": int(idc), "aprobado": aprobado}).encode(),
        headers={"Content-Type": "application/json", "X-API-Key": os.environ.get("API_KEY", ""),
                 "X-Usuario": quien})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.loads(r.read().decode() or "{}")
        return f"Pedido {idc}: {d.get('estado') or d.get('error')}"
    except urllib.error.HTTPError as e:
        return f"Pedido {idc}: rechazado por el gateway ({e.code}: {e.read().decode()[:120]})"
    except Exception as e:  # noqa: BLE001
        return f"Pedido {idc}: gateway no disponible ({type(e).__name__})"


def _vista_aprobaciones(quien: str = "", puede: bool = True) -> str:
    """Objetivo: los pedidos que esperan decisión humana, con Aprobar/Rechazar.

    Vive acá y no en el monitor porque **aprobar cambia un pedido real**: el monitor es para
    observar. Quien decide es el usuario CONECTADO, fijado por el servidor, así que la aprobación
    queda a nombre de una persona.

    Entradas: quien (str) el usuario conectado; puede (bool) si tiene permiso de aprobar.
    Salida: str — el HTML."""
    from src.agente_catering import registro  # noqa: PLC0415

    try:
        pend = registro.cotizaciones("pendiente_aprobacion")
    except Exception as e:  # noqa: BLE001
        return f"<p class=hint>Registro del catering no disponible ({html.escape(type(e).__name__)}).</p>"
    tr = ""
    for c in pend:
        decision = (f"<form class=inline method=post action='/aprobaciones/decidir'>{_campo_csrf()}"
                    f"<input type=hidden name=id value={c['id']}>"
                    f"<button name=aprobado value=1>Aprobar</button> "
                    f"<button class=danger name=aprobado value=0>Rechazar</button></form>"
                    if puede else "<span class=hint>sin permiso para aprobar</span>")
        tr += (f"<tr><td>{c['id']}</td><td>{html.escape(str(c['usuario']))}</td>"
               f"<td>{c['total']}</td><td>{c['descuento']}</td>"
               f"<td>{html.escape(str(c['motivo'] or ''))}</td><td>{decision}</td></tr>")
    firma = (f"<p class=hint>Decides como <b>{html.escape(quien)}</b>, el usuario con el que entraste: "
             f"la aprobacion queda a tu nombre.</p>" if puede else
             f"<p class=hint>Tu usuario <b>{html.escape(quien)}</b> puede ver los pedidos pendientes, "
             f"pero no decidir sobre ellos.</p>")
    return (firma +
            "<table><tr><th>N°</th><th>Vendedor</th><th>Total</th><th>Desc. %</th><th>Motivo</th>"
            f"<th>Decisión</th></tr>{tr or '<tr><td colspan=6 class=hint>— sin pedidos pendientes —</td></tr>'}</table>"
            '<p class=hint>El historial de lo decidido, con quién y cuándo, está en '
            '<a href="/auditoria-aprobaciones">Auditoría</a> del monitor.</p>')


def _vista_usuarios(yo: str = "", solo_lectura: bool = False) -> str:
    """Objetivo: módulo de administración de usuarios: alta, rol, reset de clave y baja.
    Entradas: yo (str) el admin conectado, para no dejarlo borrarse a sí mismo.
    Salida: str — el HTML."""
    filas = usuarios.listar()
    cuantos_admin = sum(1 for u in filas if u.get("rol") == "admin")
    tr = ""
    for u in filas:
        nombre = u["usuario"]
        rol = u.get("rol") or "user"
        yo_mismo = nombre == yo
        # El último admin no se puede degradar ni borrar: dejaría la administración sin dueño.
        ultimo_admin = rol == "admin" and cuantos_admin == 1
        opciones = "".join(
            f"<option value={r}{' selected' if r == rol else ''}>{r} ({_DOMINIO[r]})</option>"
            for r in usuarios.ROLES)
        if solo_lectura:
            celda_rol = html.escape(rol)
        elif ultimo_admin:
            celda_rol = f"{html.escape(rol)} <span class=hint>· unico admin</span>"
        else:
            celda_rol = (f"<form class=inline method=post action='/usuarios/rol'>{_campo_csrf()}"
                         f"<input type=hidden name=usuario value='{html.escape(nombre)}'>"
                         f"<select name=rol>{opciones}</select><button>Cambiar</button></form>")
        if solo_lectura:
            celda_baja = "<span class=hint>solo lectura</span>"
        elif yo_mismo or ultimo_admin:
            motivo = "es tu propia cuenta" if yo_mismo else "es el unico admin"
            celda_baja = f"<span class=hint>no se puede dar de baja: {motivo}</span>"
        else:
            celda_baja = (f"<form class=inline method=post action='/usuarios/baja' "
                          f"onsubmit=\"return confirm('Dar de baja a {html.escape(nombre)}?')\">"
                          f"{_campo_csrf()}<input type=hidden name=usuario value='{html.escape(nombre)}'>"
                          f"<button class=danger>Dar de baja</button></form>")
        if solo_lectura:
            celda_reset = "<td><span class=hint>solo lectura</span></td>"
        else:
            celda_reset = (f"<td><form class=inline method=post action='/usuarios/reset'>{_campo_csrf()}"
                           f"<input type=hidden name=usuario value='{html.escape(nombre)}'>"
                           f"<input name=clave type=password placeholder='nueva clave' required>"
                           f"<button>Resetear</button></form></td>")
        yo_marca = " <span class=hint>(tu)</span>" if yo_mismo else ""
        tr += (f"<tr><td>{html.escape(nombre)}{yo_marca}</td>"
               f"<td>{celda_rol}</td>"
               f"<td>{'si' if u.get('debe_cambiar') else 'no'}</td>"
               f"<td>{html.escape(str(u.get('ts') or ''))[:16]}</td>"
               f"{celda_reset}"
               f"<td>{celda_baja}</td></tr>")

    opciones_alta = "".join(f"<option value={r}>{r} ({_DOMINIO[r]})</option>" for r in usuarios.ROLES)
    alta = "" if solo_lectura else (
        f"<form class=row method=post action='/usuarios/add'>{_campo_csrf()}"
        f"<input name=usuario placeholder='usuario' required>"
        f"<input name=clave type=password placeholder='clave inicial' required>"
        f"<select name=rol>{opciones_alta}</select>"
        f"<button>Crear usuario</button></form>")
    return (alta
            + f"<p class=hint>Un usuario nuevo entra con esa clave y <b>debe cambiarla</b> en su primer"
            f" ingreso. La misma cuenta sirve para los tres sitios; lo que cambia es el rol:</p>"
            f"<p class=hint><b>admin</b>: chat, monitor y administracion, con acciones &middot; "
            f"<b>supervisor</b>: chat y monitor, puede aprobar &middot; "
            f"<b>lector</b>: ve el monitor y la administracion, <b>sin accionar</b> (revision) &middot; "
            f"<b>user</b>: solo el chat, como vendedor.</p>"
            f"<p class=hint>Resetear deja la clave indicada y obliga a cambiarla en el proximo ingreso."
            f" No existe forma de ver una clave: se guardan con PBKDF2 y salt por usuario.</p>"
            f"<table><tr><th>Usuario</th><th>Rol</th><th>Debe cambiar</th><th>Ultimo cambio</th>"
            f"<th>Resetear clave</th><th>Baja</th></tr>{tr}</table>")


# Los secretos que el sistema sabe rotar por web. Cada uno dice qué pasa al cambiarlo, porque
# cambiar una clave sin saber si hay que reiniciar es la mitad del problema.
_ROTABLES = (
    ("GOOGLE_API_KEY", "Clave de Gemini", "El router, el ReAct y los embeddings del RAG. "
     "Requiere reiniciar tfc2-api y tfc2-langgraph para que la tomen."),
    ("API_KEY", "Clave del gateway", "La que exige el gateway en X-API-Key. "
     "Si la cambias, los tres sitios dejan de hablarle hasta reiniciarlos."),
    ("SMTP_PASS", "Clave del buzón de correo", "El envío de cotizaciones. Toma efecto al reiniciar tfc2-api."),
    ("REDIS_URL", "Conexión del Redis del RAG", "El índice documental. Lleva la clave embebida, "
     "así que se guarda completa y nunca se muestra."),
)


def _vista_rotar_secretos(solo_lectura: bool = False) -> str:
    """Objetivo: rotar los secretos conocidos sin entrar al servidor ni editar `/etc/tfc2.env`.

    Vive en la administración y no en el monitor porque **escribe**: el monitor observa. El valor
    nunca se muestra —ni al escribirlo: el campo es `type=password`— y queda en el almacén de
    configuración, que `/etc/tfc2.env` sigue teniendo prioridad para pisar.

    Entradas: solo_lectura (bool). Salida: str — el HTML."""
    from src.config import ajustes  # noqa: PLC0415

    try:
        puestos = ajustes.todos()
    except Exception:  # noqa: BLE001
        puestos = {}
    tr = ""
    for clave, titulo, efecto in _ROTABLES:
        actual = puestos.get(clave) or ""
        estado = (f"<span class=hint>definida aquí ({len(actual)} car.)</span>" if actual
                  else "<span class=hint>no definida aquí — se usa la de /etc/tfc2.env</span>")
        campo = ("<span class=hint>solo lectura</span>" if solo_lectura else
                 f"<form class=inline method=post action='/config/set'>{_campo_csrf()}"
                 f"<input type=hidden name=clave value='{clave}'>"
                 f"<input name=valor type=password placeholder='nuevo valor' required autocomplete=off>"
                 f"<button>Rotar</button></form>")
        tr += (f"<tr><td><b>{html.escape(titulo)}</b><br><span class=hint>{clave}</span></td>"
               f"<td>{estado}</td><td class=hint>{html.escape(efecto)}</td><td>{campo}</td></tr>")
    return ("<h2>Rotar un secreto</h2>"
            "<p class=hint>Para cuando hay que <b>cambiar una clave</b> sin entrar al servidor. El "
            "valor no se muestra nunca, ni mientras lo escribes. Queda en el almacén de "
            "configuración; <code>/etc/tfc2.env</code> tiene prioridad sobre él, así que si la "
            "clave también está ahí, hay que cambiarla ahí.</p>"
            "<table><tr><th>Secreto</th><th>Estado</th><th>A qué afecta</th><th>Rotar</th></tr>"
            f"{tr}</table>")


def _vista_config() -> str:
    from src.config import ajustes  # noqa: PLC0415
    datos = ajustes.todos()
    tr = "".join(
        f"<tr><td>{html.escape(k)}</td><td>{_mask(k, v)}</td>"
        f"<td><form class=inline method=post action='/config/set'>{_campo_csrf()}"
        f"<input type=hidden name=clave value='{html.escape(k)}'>"
        f"<input name=valor placeholder='nuevo valor'><button>Fijar</button></form></td></tr>"
        for k, v in sorted(datos.items()))
    return (f"<p class=hint>Almacén de configuración (no reemplaza a <code>/etc/tfc2.env</code>, que "
            f"tiene prioridad). Los valores sensibles se muestran enmascarados.</p>"
            f"<form class=row method=post action='/config/set'>{_campo_csrf()}"
            f"<input name=clave placeholder='CLAVE' required><input name=valor placeholder='valor' required>"
            f"<button>Fijar/crear</button></form>"
            f"<table><tr><th>Clave</th><th>Valor</th><th>Editar</th></tr>{tr or '<tr><td colspan=3 class=hint>sin claves en el almacén</td></tr>'}</table>")


def _vista_perfiles() -> str:
    return ("<p class=hint>Ver o editar el perfil de un usuario (nombre, idioma, saludo).</p>"
            "<form class=row method=get action='/perfiles'>"
            "<input name=usuario placeholder='usuario' required><button>Ver perfil</button></form>")


def _vista_perfil(usuario: str) -> str:
    from src.memoria import bd  # noqa: PLC0415
    p = bd.obtener_perfil(usuario)
    return (f"<p>Usuario: <b>{html.escape(usuario)}</b></p>"
            f"<form class=row method=post action='/perfiles/guardar'>{_campo_csrf()}"
            f"<input type=hidden name=usuario value='{html.escape(usuario)}'>"
            f"<input name=nombre placeholder='nombre' value='{html.escape(p.get('nombre') or '')}'>"
            f"<input name=idioma placeholder='idioma' value='{html.escape(p.get('idioma') or '')}'>"
            f"<input name=saludo placeholder='saludo' value='{html.escape(p.get('saludo') or '')}'>"
            f"<button>Guardar perfil</button></form>")


def _vista_catalogo() -> str:
    from src.catalogo import bd_catalogo as cat  # noqa: PLC0415
    r = cat.resumen()
    # --- ingredientes (editables) ---
    ings = cat.listar_ingredientes()
    tr_i = "".join(
        f"<tr><form class=inline method=post action='/catalogo/ingrediente'>{_campo_csrf()}"
        f"<td>{html.escape(i['nombre'])}<input type=hidden name=nombre value='{html.escape(i['nombre'])}'></td>"
        f"<td><input name=unidad size=8 value='{html.escape(i['unidad'])}'></td>"
        f"<td><input name=precio_clp size=7 value='{i['precio_clp']}'></td>"
        f"<td><input name=kcal size=5 value='{i['kcal']}'></td>"
        f"<td><input name=grupo size=9 value='{html.escape(i.get('grupo') or '')}'></td>"
        f"<td><input name=alergenos size=16 value='{html.escape(i.get('alergenos') or '')}'></td>"
        f"<td><button>Guardar</button></form>"
        f"<form class=inline method=post action='/catalogo/ingrediente/borrar'>{_campo_csrf()}"
        f"<input type=hidden name=nombre value='{html.escape(i['nombre'])}'>"
        f"<button class=danger>Borrar</button></form></td></tr>"
        for i in ings)
    tabla_i = (f"<h2>Ingredientes ({r['ingredientes']})</h2>"
               f"<form class=row method=post action='/catalogo/ingrediente'>{_campo_csrf()}"
               f"<input name=nombre placeholder='ingrediente' required><input name=unidad placeholder='unidad (g/ml/unidad)' required>"
               f"<input name=precio_clp placeholder='CLP/unidad' required><input name=kcal placeholder='kcal'>"
               f"<input name=grupo placeholder='grupo'><input name=alergenos placeholder='alergenos (coma)'>"
               f"<button>Agregar/editar</button></form>"
               f"<table><tr><th>Ingrediente</th><th>Unidad</th><th>CLP/u</th><th>kcal</th><th>grupo</th>"
               f"<th>alérgenos</th><th>Acción</th></tr>{tr_i}</table>")
    # --- recetas (por cocina, con costeo y acceso a sus ítems) ---
    secciones = []
    for cocina in ("chilena", "peruana", "china"):
        tr = "".join(
            f"<tr><td><a href='/catalogo/receta?nombre={urllib.parse.quote(rc['nombre'])}'>{html.escape(rc['nombre'])}</a></td>"
            f"<td>{html.escape(rc['tipo'])}</td><td>{rc['porciones_base']}</td>"
            f"<td>{cat.costear_receta(rc['nombre'], 4).get('por_persona_clp','?')} CLP</td>"
            f"<td><form class=inline method=post action='/catalogo/receta/borrar'>{_campo_csrf()}"
            f"<input type=hidden name=nombre value='{html.escape(rc['nombre'])}'>"
            f"<button class=danger>Borrar</button></form></td></tr>"
            for rc in cat.listar_recetas(cocina))
        secciones.append(f"<h2>Recetas · {cocina} ({r['por_cocina'].get(cocina,0)})</h2><table>"
                         f"<tr><th>Receta</th><th>Tipo</th><th>Porc.base</th><th>Costo/persona (x4)</th><th></th></tr>{tr}</table>")
    nueva = ("<h2>Nueva receta</h2>"
             "<form class=row method=post action='/catalogo/receta'>{_campo_csrf()}"
             "<input name=nombre placeholder='nombre' required>"
             "<select name=cocina><option>chilena</option><option>peruana</option><option>china</option></select>"
             "<select name=tipo><option>entrada</option><option>fondo</option><option>acompanamiento</option>"
             "<option>postre</option><option>bebida</option></select>"
             "<input name=porciones_base size=4 placeholder='porc.' required>"
             "<input name=descripcion placeholder='descripción'>"
             "<label class=hint><input type=checkbox name=sensible_calor value=1> sensible al calor</label>"
             "<button>Crear</button></form>"
             "<p class=hint>Para editar los ingredientes de una receta y ver su costeo, haz clic en su nombre.</p>")
    return f"<p class=hint>Catálogo en PostgreSQL ({r['backend']}); editable.</p>{tabla_i}{''.join(secciones)}{nueva}"


def _vista_receta(nombre: str) -> str:
    from src.catalogo import bd_catalogo as cat  # noqa: PLC0415
    r = cat.ver_receta(nombre)
    if "nota" in r:
        return f"<p class=hint>{html.escape(r['nota'])}</p>"
    costo = cat.costear_receta(nombre, 4)
    items = "".join(
        f"<tr><td>{html.escape(it['ingrediente'])}</td>"
        f"<td><form class=inline method=post action='/catalogo/item'>{_campo_csrf()}"
        f"<input type=hidden name=receta value='{html.escape(nombre)}'>"
        f"<input type=hidden name=ingrediente value='{html.escape(it['ingrediente'])}'>"
        f"<input name=cantidad size=6 value='{it['cantidad']}'> {html.escape(it['unidad'])}"
        f"<button>Guardar</button></form></td>"
        f"<td><form class=inline method=post action='/catalogo/item/borrar'>{_campo_csrf()}"
        f"<input type=hidden name=receta value='{html.escape(nombre)}'>"
        f"<input type=hidden name=ingrediente value='{html.escape(it['ingrediente'])}'>"
        f"<button class=danger>Quitar</button></form></td></tr>"
        for it in r["ingredientes"])
    ings = cat.listar_ingredientes()
    opts = "".join(f"<option>{html.escape(i['nombre'])}</option>" for i in ings)
    return (f"<p><a href='/catalogo'>&larr; Catálogo</a></p>"
            f"<p><b>{html.escape(nombre)}</b> · {html.escape(r['cocina'])} · {html.escape(r['tipo'])} · "
            f"porciones base {r['porciones_base']}</p>"
            f"<p class=hint>{html.escape(r.get('descripcion') or '')}</p>"
            f"<p><b>Costo (4 personas):</b> {costo.get('total_clp','?')} CLP · "
            f"{costo.get('por_persona_clp','?')} CLP/persona · <b>Alérgenos:</b> "
            f"{', '.join(cat.alergenos_de(nombre)) or '—'}</p>"
            f"<h2>Ingredientes de la receta</h2>"
            f"<form class=row method=post action='/catalogo/item'>{_campo_csrf()}"
            f"<input type=hidden name=receta value='{html.escape(nombre)}'>"
            f"<select name=ingrediente>{opts}</select><input name=cantidad size=6 placeholder='cantidad' required>"
            f"<button>Agregar ingrediente</button></form>"
            f"<table><tr><th>Ingrediente</th><th>Cantidad</th><th></th></tr>{items}</table>")


class Handler(BaseHTTPRequestHandler):
    server_version = "tfc2-admin"

    def _responder(self, body: bytes, status: int = 200, cookie: str | None = None):
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("X-Content-Type-Options", "nosniff")
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _redirect(self, to: str, msg: str = "", cookie: str | None = None):
        if msg:
            to += ("&" if "?" in to else "?") + "msg=" + urllib.parse.quote(msg)
        self.send_response(303)
        self.send_header("Location", to)
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _admin(self) -> str | None:
        """Objetivo: el usuario conectado que puede VER la administración, o None. El rol se relee
        de la tabla en cada petición, así que degradar a alguien le corta el acceso al instante.
        Salida: str | None."""
        u = SESIONES.usuario(self.headers)
        return u if u and sesion.autorizado(u, sesion.ROLES_VER_ADMIN) else None

    def _puede_accionar(self, usuario: str) -> bool:
        """Objetivo: decir si el usuario puede CAMBIAR datos, no solo mirarlos.
        Entradas: usuario (str). Salida: bool."""
        return sesion.autorizado(usuario, sesion.ROLES_ACTUAR_ADMIN)

    def _form(self) -> dict:
        n = int(self.headers.get("Content-Length", "0") or 0)
        raw = self.rfile.read(n).decode("utf-8") if n else ""
        return {k: v[0] for k, v in urllib.parse.parse_qs(raw).items()}

    def do_GET(self):  # noqa: N802
        ruta_cruda = urllib.parse.urlparse(self.path).path.rstrip("/") or "/"
        if ruta_cruda == "/login":
            return self._responder(sesion.pagina_login("Ingreso · Administracion",
                                                       "Administracion del sistema"))
        quien = SESIONES.usuario(self.headers)
        if not quien:
            return self._redirect("/login")
        if sesion.debe_estrenar_clave(quien):
            return self._responder(sesion.pagina_estrena_tu_clave(quien), 403)
        # Un supervisor NO entra a la administración… salvo a /aprobaciones, que es su trabajo
        # (propuesta §1.1). Se resuelve antes del permiso general, no después.
        ruta_pedida = urllib.parse.urlparse(self.path).path.rstrip("/") or "/"
        puede_aprobar = sesion.autorizado(quien, sesion.ROLES_APROBAR)
        if ruta_pedida == "/aprobaciones":
            if not (puede_aprobar or sesion.autorizado(quien, sesion.ROLES_VER_ADMIN)):
                return self._responder(sesion.pagina_sin_permiso(quien, "las aprobaciones"), 403)
            q0 = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            return self._responder(_pagina(
                "Pedidos pendientes de aprobación", _vista_aprobaciones(quien, puede_aprobar),
                (q0.get("msg") or [""])[0], quien=quien,
                solo_lectura=not puede_aprobar,
                solo_aprobar=not sesion.autorizado(quien, sesion.ROLES_VER_ADMIN)))
        if not sesion.autorizado(quien, sesion.ROLES_VER_ADMIN):
            return self._responder(sesion.pagina_sin_permiso(quien, "la administracion del sistema"), 403)
        solo_lectura = not self._puede_accionar(quien)
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        msg = (q.get("msg") or [""])[0]
        ruta = u.path
        try:
            if ruta == "/":
                return self._responder(_pagina("Inicio", _vista_inicio(), msg, quien=quien, solo_lectura=solo_lectura))
            if ruta == "/destinatarios":
                return self._responder(_pagina("Allowlist de correo", _vista_destinatarios(), msg, quien=quien, solo_lectura=solo_lectura))
            if ruta == "/usuarios":
                return self._responder(_pagina("Usuarios", _vista_usuarios(quien, solo_lectura), msg, quien=quien, solo_lectura=solo_lectura))
            if ruta == "/config":
                cuerpo = _vista_rotar_secretos(solo_lectura) + "<hr style='margin:26px 0;border:0;border-top:1px solid #26304a'>" + _vista_config()
                return self._responder(_pagina("Configuración", cuerpo, msg, quien=quien, solo_lectura=solo_lectura))
            if ruta == "/perfiles":
                usuario = (q.get("usuario") or [""])[0]
                cuerpo = _vista_perfiles() + (_vista_perfil(usuario) if usuario else "")
                return self._responder(_pagina("Perfiles", cuerpo, msg, quien=quien, solo_lectura=solo_lectura))
            if ruta == "/catalogo":
                return self._responder(_pagina("Catálogo (editable)", _vista_catalogo(), msg, quien=quien, solo_lectura=solo_lectura))
            if ruta == "/catalogo/receta":
                nombre = (q.get("nombre") or [""])[0]
                return self._responder(_pagina(f"Receta: {nombre}", _vista_receta(nombre), msg, quien=quien, solo_lectura=solo_lectura))
        except Exception as e:  # noqa: BLE001
            return self._responder(_pagina("Error", f"<p class=hint>{html.escape(type(e).__name__)}: {html.escape(str(e))}</p>", quien=quien), 500)
        return self._responder(_pagina("No encontrado", "<p>Ruta no encontrada.</p>"), 404)

    def do_POST(self):  # noqa: N802
        ruta_cruda = urllib.parse.urlparse(self.path).path.rstrip("/") or "/"
        if ruta_cruda == "/login":
            f = self._form()
            usr = (f.get("usuario") or "").strip()
            if sesion.throttled(usr):
                return self._responder(sesion.pagina_login(
                    "Ingreso · Administracion", "Administracion del sistema",
                    "Demasiados intentos. Espera unos minutos."), 429)
            if usuarios.verificar(usr, f.get("clave") or "") and sesion.debe_estrenar_clave(usr):
                # Clave correcta pero INICIAL (compartida): al chat, que es donde se cambia.
                sesion.exito(usr)
                return self._responder(sesion.pagina_estrena_tu_clave(usr), 403)
            if usuarios.verificar(usr, f.get("clave") or ""):
                sesion.exito(usr)
                return self._redirect("/", cookie=SESIONES.set_cookie(SESIONES.nueva(usr), COOKIE_SEGURA))
            sesion.fallo(usr)
            return self._responder(sesion.pagina_login(
                "Ingreso · Administracion", "Administracion del sistema",
                "Usuario o clave incorrectos."), 401)
        # La sesión se resuelve ANTES del permiso general: un supervisor no puede "ver la
        # administración" y sin embargo tiene que poder decidir en /aprobaciones. Resolverlo
        # después lo echaba al login (lo cazó una prueba).
        quien = SESIONES.usuario(self.headers)
        if not quien:
            return self._redirect("/login")
        if sesion.debe_estrenar_clave(quien):
            return self._responder(sesion.pagina_estrena_tu_clave(quien), 403)
        if ruta_cruda == "/logout":
            SESIONES.cerrar(self.headers)
            return self._redirect("/login", cookie=SESIONES.borrar_cookie(COOKIE_SEGURA))
        if ruta_cruda == "/aprobaciones/decidir":
            f = self._form()
            if not sesion.autorizado(quien, sesion.ROLES_APROBAR):
                traza.registrar_auditoria(quien, "administracion", ruta_cruda, "",
                                          "sin permiso para aprobar", "rechazado")
                return self._responder(sesion.pagina_solo_lectura(quien, "las aprobaciones"), 403)
            if not _csrf_ok(f):
                traza.registrar_auditoria(quien, "administracion", ruta_cruda, "", "token CSRF invalido", "rechazado")
                return self._responder(_pagina("Formulario vencido",
                                               "<p>Recarga la pagina e intenta de nuevo.</p>"), 403)
            idc = (f.get("id") or "").strip()
            if not idc.isdigit():
                return self._redirect("/aprobaciones", "Falta el N° de pedido.")
            aprobado = f.get("aprobado") == "1"
            msg = _aprobar_via_gateway(idc, aprobado, quien)
            traza.registrar_auditoria(quien, "administracion", "/aprobaciones/decidir",
                                      f"cotizacion {idc}", "aprobado" if aprobado else "rechazado")
            return self._redirect("/aprobaciones", msg)

        # De acá en adelante, lo normal de la administración: hay que poder verla…
        if not sesion.autorizado(quien, sesion.ROLES_VER_ADMIN):
            return self._responder(sesion.pagina_sin_permiso(quien, "la administracion del sistema"), 403)
        # …y un lector la recorre sin ejecutar ninguna acción que cambie datos.
        if not self._puede_accionar(quien):
            # El intento rechazado también se audita: un revisor que empuja la puerta es
            # información, no ruido.
            traza.registrar_auditoria(quien, "administracion", ruta_cruda, "",
                                      "sin permiso para accionar", "rechazado")
            return self._responder(sesion.pagina_solo_lectura(quien, "la administracion"), 403)
        return self._post_autenticado(quien)

    def _post_autenticado(self, quien: str):  # noqa: N802
        """Objetivo: atender un POST de alguien ya autenticado como admin.
        Entradas: quien (str) el admin conectado. Salida: la respuesta HTTP."""
        ruta = urllib.parse.urlparse(self.path).path
        f = self._form()
        if not _csrf_ok(f):
            traza.registrar_auditoria(quien, "administracion", ruta, "", "token CSRF invalido", "rechazado")
            return self._responder(_pagina(
                "Formulario vencido",
                "<p>El formulario vencio o viene de otro sitio. Recarga la pagina e intenta de nuevo.</p>"), 403)
        # Se audita ANTES de ejecutar, con los valores sensibles tapados: si la acción revienta a
        # mitad de camino, igual queda constancia de que alguien la intentó y con qué.
        traza.registrar_auditoria(quien, "administracion", ruta,
                                  f.get("usuario") or f.get("correo") or f.get("clave_cfg")
                                  or f.get("nombre") or "", traza._sin_secretos(f))
        try:
            if ruta == "/destinatarios/add":
                from src.memoria import bd  # noqa: PLC0415
                bd.registrar_destinatario(f.get("correo", ""), f.get("nombre", ""))
                return self._redirect("/destinatarios", "Destinatario agregado.")
            if ruta == "/destinatarios/baja":
                from src.memoria import bd  # noqa: PLC0415
                bd.baja_destinatario(f.get("correo", ""))
                return self._redirect("/destinatarios", "Destinatario dado de baja.")
            if ruta == "/usuarios/add":
                nombre = (f.get("usuario") or "").strip()
                rol = f.get("rol") or "user"
                if rol not in usuarios.ROLES:
                    return self._redirect("/usuarios", f"Rol desconocido: {rol}.")
                if usuarios.existe(nombre):
                    # `crear()` hace UPSERT: avisar en vez de pisarle la clave a alguien sin querer.
                    return self._redirect("/usuarios", f"{nombre} ya existe: usa Resetear o Cambiar rol.")
                usuarios.crear(nombre, f.get("clave", ""), rol)
                return self._redirect("/usuarios", f"Usuario {nombre} creado con rol {rol}.")
            if ruta == "/usuarios/reset":
                objetivo = (f.get("usuario") or "").strip()
                if not usuarios.resetear_clave(objetivo, f.get("clave", "")):
                    return self._redirect("/usuarios", "No se pudo: la clave necesita 6 caracteres o mas.")
                return self._redirect("/usuarios", f"Clave de {objetivo} reseteada; debera cambiarla al entrar.")
            if ruta == "/usuarios/rol":
                objetivo = (f.get("usuario") or "").strip()
                rol = f.get("rol") or ""
                # Dejar la administración sin ningún admin sería irreversible desde la web.
                if objetivo in usuarios.admins() and rol != "admin" and len(usuarios.admins()) == 1:
                    return self._redirect("/usuarios", "No: quedaria sin ningun administrador.")
                if not usuarios.cambiar_rol(objetivo, rol):
                    return self._redirect("/usuarios", f"No se pudo cambiar el rol a {rol}.")
                return self._redirect("/usuarios", f"{objetivo} ahora es {rol}.")
            if ruta == "/usuarios/baja":
                objetivo = (f.get("usuario") or "").strip()
                if objetivo == quien:
                    return self._redirect("/usuarios", "No puedes darte de baja a ti mismo.")
                if objetivo in usuarios.admins() and len(usuarios.admins()) == 1:
                    return self._redirect("/usuarios", "No: es el unico administrador.")
                if not usuarios.eliminar(objetivo):
                    return self._redirect("/usuarios", f"{objetivo} no existe.")
                return self._redirect("/usuarios", f"Usuario {objetivo} dado de baja.")
            if ruta == "/config/set":
                from src.config import ajustes  # noqa: PLC0415
                ok = ajustes.set(f.get("clave", ""), f.get("valor", ""))
                return self._redirect("/config", "Config guardada." if ok else "Rechazada (revisa el valor).")
            if ruta == "/perfiles/guardar":
                from src.memoria import bd  # noqa: PLC0415
                bd.guardar_perfil(f.get("usuario", ""), nombre=f.get("nombre", ""),
                                  idioma=f.get("idioma", ""), saludo=f.get("saludo", ""))
                return self._redirect("/perfiles?usuario=" + urllib.parse.quote(f.get("usuario", "")), "Perfil guardado.")
            if ruta == "/catalogo/ingrediente":
                from src.catalogo import bd_catalogo as cat  # noqa: PLC0415
                cat.upsert_ingrediente(f.get("nombre", ""), f.get("unidad", ""), f.get("precio_clp") or 0,
                                       f.get("kcal") or 0, f.get("grupo", ""), f.get("alergenos", ""))
                return self._redirect("/catalogo", "Ingrediente guardado.")
            if ruta == "/catalogo/ingrediente/borrar":
                from src.catalogo import bd_catalogo as cat  # noqa: PLC0415
                ok = cat.borrar_ingrediente(f.get("nombre", ""))
                return self._redirect("/catalogo", "Ingrediente borrado." if ok else "No se puede borrar (en uso).")
            if ruta == "/catalogo/receta":
                from src.catalogo import bd_catalogo as cat  # noqa: PLC0415
                cat.upsert_receta(f.get("nombre", ""), f.get("cocina", ""), f.get("tipo", ""),
                                  f.get("porciones_base") or 0, f.get("descripcion", ""), bool(f.get("sensible_calor")))
                return self._redirect("/catalogo", "Receta guardada.")
            if ruta == "/catalogo/receta/borrar":
                from src.catalogo import bd_catalogo as cat  # noqa: PLC0415
                cat.borrar_receta(f.get("nombre", ""))
                return self._redirect("/catalogo", "Receta borrada.")
            if ruta == "/catalogo/item":
                from src.catalogo import bd_catalogo as cat  # noqa: PLC0415
                cat.set_item(f.get("receta", ""), f.get("ingrediente", ""), f.get("cantidad") or 0)
                return self._redirect("/catalogo/receta?nombre=" + urllib.parse.quote(f.get("receta", "")), "Ítem guardado.")
            if ruta == "/catalogo/item/borrar":
                from src.catalogo import bd_catalogo as cat  # noqa: PLC0415
                cat.borrar_item(f.get("receta", ""), f.get("ingrediente", ""))
                return self._redirect("/catalogo/receta?nombre=" + urllib.parse.quote(f.get("receta", "")), "Ítem quitado.")
        except Exception as e:  # noqa: BLE001
            return self._responder(_pagina("Error", f"<p class=hint>{html.escape(type(e).__name__)}: {html.escape(str(e))}</p>"), 500)
        return self._responder(_pagina("No encontrado", "<p>Ruta no encontrada.</p>"), 404)

    def log_message(self, *a):  # noqa: D401 - silenciar el log por defecto
        return


def main() -> None:
    """Objetivo: arrancar la app de administración. Salida: None (sirve hasta que se la detenga).

    No comprueba credenciales en el entorno: ya no tiene. Entra por sesión contra la tabla de
    usuarios y exige rol `admin` (ADR-0004). Si la tabla no tuviera ningún admin, nadie podría
    entrar: `tools/usuarios_bootstrap.py` lo recupera desde el entorno."""
    if not usuarios.admins():
        print("[admin] La tabla de usuarios no tiene ningun admin: nadie podra entrar. "
              "Corre 'uv run python -m tools.usuarios_bootstrap' para recuperarlo.")
    print(f"Admin en http://{HOST}:{PORT} (login por sesion, rol admin; CRUD de datos configurables)")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
