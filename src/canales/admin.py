# --8<-- encabezado-grupo
# Archivo: src/canales/admin.py
# Objetivo: App de administración (CRUD) de los datos configurables: allowlist, usuarios, config, perfiles, catálogo.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261128
# Última modificación: 20261128
# --8<-- fin-encabezado-grupo
"""Backoffice de **administración** (stdlib http.server, Basic Auth) para editar/borrar/cambiar los
datos configurables del sistema, vía la **misma capa de datos** que usa la app (así la migración a
PostgreSQL del Hito 2 no obliga a tocar esta app):

- **Allowlist (destinatarios):** listar · agregar · dar de baja  (src/memoria/bd.py)
- **Usuarios (login):** listar · crear · resetear clave          (src/config/usuarios.py)
- **Config (almacén de ajustes):** listar · fijar/editar         (src/config/ajustes.py)
- **Perfiles:** ver · editar (nombre/idioma/saludo)              (src/memoria/bd.py)
- **Catálogo (3 cocinas):** listar · crear/editar · borrar        (src/catalogo/bd_catalogo.py)
  (recetas, ingredientes y los ítems de cada receta; lo que se edita aquí lo ve el agente
  `cocinachilena`, que delega en el mismo catálogo.)

Auth: `ADMIN_USER`/`ADMIN_PASS`; si no están, usa `MONITOR_USER`/`MONITOR_PASS` (credenciales del
monitor, por pedido). Escucha en `ADMIN_HOST:ADMIN_PORT` (def. 127.0.0.1:8823), solo tras el proxy HTTPS.
"""
from __future__ import annotations

import base64
import html
import os
import sys
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# Permite `python src/canales/admin.py`: el root del repo debe estar en sys.path para importar `src.*`.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from dotenv import load_dotenv  # noqa: E402

load_dotenv()

HOST = os.environ.get("ADMIN_HOST", "127.0.0.1")
PORT = int(os.environ.get("ADMIN_PORT", "8823"))
# Credenciales: ADMIN_* o, si no, las del monitor (duplicadas por pedido del equipo).
USER = os.environ.get("ADMIN_USER") or os.environ.get("MONITOR_USER", "")
PASS = os.environ.get("ADMIN_PASS") or os.environ.get("MONITOR_PASS", "")

_SECRETO = ("key", "pass", "token", "secret", "dsn", "clave")


def _es_secreto(clave: str) -> bool:
    c = clave.lower()
    return any(s in c for s in _SECRETO)


def _mask(clave: str, valor: str) -> str:
    v = valor or ""
    return f"••• ({len(v)} car.)" if _es_secreto(clave) and v else html.escape(v)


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

_NAV = ('<nav><a href="/">Inicio</a><a href="/destinatarios">Allowlist</a>'
        '<a href="/usuarios">Usuarios</a><a href="/config">Config</a>'
        '<a href="/perfiles">Perfiles</a><a href="/catalogo">Catálogo</a></nav>')


def _pagina(titulo: str, cuerpo: str, msg: str = "") -> bytes:
    aviso = f'<div class="msg">{html.escape(msg)}</div>' if msg else ""
    doc = (f"<!doctype html><html lang=es><head><meta charset=utf-8>"
           f"<meta name=viewport content='width=device-width,initial-scale=1'>"
           f"<title>Administración · Sabores de Chile</title>{_ESTILO}</head><body>"
           f"<header><h1>Administración · Catering Sabores de Chile</h1></header>{_NAV}"
           f"<main>{aviso}<h2>{html.escape(titulo)}</h2>{cuerpo}</main></body></html>")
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
        f"<td><form class=inline method=post action='/destinatarios/baja'>"
        f"<input type=hidden name=correo value='{html.escape(d['correo'])}'>"
        f"<button class=danger>Dar de baja</button></form></td></tr>"
        for d in filas)
    return (f"<form class=row method=post action='/destinatarios/add'>"
            f"<input name=correo placeholder='correo@dominio.cl' required>"
            f"<input name=nombre placeholder='nombre (opcional)'>"
            f"<button>Agregar a la allowlist</button></form>"
            f"<table><tr><th>Correo</th><th>Nombre</th><th>Activo</th><th>Acción</th></tr>{tr}</table>")


def _vista_usuarios() -> str:
    from src.config import usuarios  # noqa: PLC0415
    filas = usuarios.listar()
    tr = "".join(
        f"<tr><td>{html.escape(u['usuario'])}</td><td>{html.escape(u.get('rol') or '')}</td>"
        f"<td>{'sí' if u.get('debe_cambiar') else 'no'}</td>"
        f"<td><form class=inline method=post action='/usuarios/reset'>"
        f"<input type=hidden name=usuario value='{html.escape(u['usuario'])}'>"
        f"<input name=clave placeholder='nueva clave' required>"
        f"<button>Resetear</button></form></td></tr>"
        for u in filas)
    return (f"<form class=row method=post action='/usuarios/add'>"
            f"<input name=usuario placeholder='usuario' required>"
            f"<input name=clave placeholder='clave inicial' required>"
            f"<select name=rol><option value=vendedor>vendedor</option>"
            f"<option value=supervisor>supervisor</option><option value=user>user</option></select>"
            f"<button>Crear usuario</button></form>"
            f"<p class=hint>Resetear deja la clave indicada y obliga a cambiarla en el próximo ingreso.</p>"
            f"<table><tr><th>Usuario</th><th>Rol</th><th>Debe cambiar</th><th>Resetear clave</th></tr>{tr}</table>")


def _vista_config() -> str:
    from src.config import ajustes  # noqa: PLC0415
    datos = ajustes.todos()
    tr = "".join(
        f"<tr><td>{html.escape(k)}</td><td>{_mask(k, v)}</td>"
        f"<td><form class=inline method=post action='/config/set'>"
        f"<input type=hidden name=clave value='{html.escape(k)}'>"
        f"<input name=valor placeholder='nuevo valor'><button>Fijar</button></form></td></tr>"
        for k, v in sorted(datos.items()))
    return (f"<p class=hint>Almacén de configuración (no reemplaza a <code>/etc/tfc2.env</code>, que "
            f"tiene prioridad). Los valores sensibles se muestran enmascarados.</p>"
            f"<form class=row method=post action='/config/set'>"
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
            f"<form class=row method=post action='/perfiles/guardar'>"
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
        f"<tr><form class=inline method=post action='/catalogo/ingrediente'>"
        f"<td>{html.escape(i['nombre'])}<input type=hidden name=nombre value='{html.escape(i['nombre'])}'></td>"
        f"<td><input name=unidad size=8 value='{html.escape(i['unidad'])}'></td>"
        f"<td><input name=precio_clp size=7 value='{i['precio_clp']}'></td>"
        f"<td><input name=kcal size=5 value='{i['kcal']}'></td>"
        f"<td><input name=grupo size=9 value='{html.escape(i.get('grupo') or '')}'></td>"
        f"<td><input name=alergenos size=16 value='{html.escape(i.get('alergenos') or '')}'></td>"
        f"<td><button>Guardar</button></form>"
        f"<form class=inline method=post action='/catalogo/ingrediente/borrar'>"
        f"<input type=hidden name=nombre value='{html.escape(i['nombre'])}'>"
        f"<button class=danger>Borrar</button></form></td></tr>"
        for i in ings)
    tabla_i = (f"<h2>Ingredientes ({r['ingredientes']})</h2>"
               f"<form class=row method=post action='/catalogo/ingrediente'>"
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
            f"<td><form class=inline method=post action='/catalogo/receta/borrar'>"
            f"<input type=hidden name=nombre value='{html.escape(rc['nombre'])}'>"
            f"<button class=danger>Borrar</button></form></td></tr>"
            for rc in cat.listar_recetas(cocina))
        secciones.append(f"<h2>Recetas · {cocina} ({r['por_cocina'].get(cocina,0)})</h2><table>"
                         f"<tr><th>Receta</th><th>Tipo</th><th>Porc.base</th><th>Costo/persona (x4)</th><th></th></tr>{tr}</table>")
    nueva = ("<h2>Nueva receta</h2>"
             "<form class=row method=post action='/catalogo/receta'>"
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
        f"<td><form class=inline method=post action='/catalogo/item'>"
        f"<input type=hidden name=receta value='{html.escape(nombre)}'>"
        f"<input type=hidden name=ingrediente value='{html.escape(it['ingrediente'])}'>"
        f"<input name=cantidad size=6 value='{it['cantidad']}'> {html.escape(it['unidad'])}"
        f"<button>Guardar</button></form></td>"
        f"<td><form class=inline method=post action='/catalogo/item/borrar'>"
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
            f"<form class=row method=post action='/catalogo/item'>"
            f"<input type=hidden name=receta value='{html.escape(nombre)}'>"
            f"<select name=ingrediente>{opts}</select><input name=cantidad size=6 placeholder='cantidad' required>"
            f"<button>Agregar ingrediente</button></form>"
            f"<table><tr><th>Ingrediente</th><th>Cantidad</th><th></th></tr>{items}</table>")


class Handler(BaseHTTPRequestHandler):
    server_version = "tfc2-admin"

    def _auth_ok(self) -> bool:
        if not (USER and PASS):
            return False
        cab = self.headers.get("Authorization", "")
        if not cab.startswith("Basic "):
            return False
        try:
            u, _, p = base64.b64decode(cab[6:]).decode("utf-8").partition(":")
        except Exception:  # noqa: BLE001
            return False
        return u == USER and p == PASS

    def _pide_auth(self):
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="Administracion Sabores de Chile"')
        self.end_headers()

    def _responder(self, body: bytes, status: int = 200):
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _redirect(self, to: str, msg: str = ""):
        if msg:
            to += ("&" if "?" in to else "?") + "msg=" + urllib.parse.quote(msg)
        self.send_response(303)
        self.send_header("Location", to)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _form(self) -> dict:
        n = int(self.headers.get("Content-Length", "0") or 0)
        raw = self.rfile.read(n).decode("utf-8") if n else ""
        return {k: v[0] for k, v in urllib.parse.parse_qs(raw).items()}

    def do_GET(self):  # noqa: N802
        if not self._auth_ok():
            return self._pide_auth()
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        msg = (q.get("msg") or [""])[0]
        ruta = u.path
        try:
            if ruta == "/":
                return self._responder(_pagina("Inicio", _vista_inicio(), msg))
            if ruta == "/destinatarios":
                return self._responder(_pagina("Allowlist de correo", _vista_destinatarios(), msg))
            if ruta == "/usuarios":
                return self._responder(_pagina("Usuarios", _vista_usuarios(), msg))
            if ruta == "/config":
                return self._responder(_pagina("Configuración", _vista_config(), msg))
            if ruta == "/perfiles":
                usuario = (q.get("usuario") or [""])[0]
                cuerpo = _vista_perfiles() + (_vista_perfil(usuario) if usuario else "")
                return self._responder(_pagina("Perfiles", cuerpo, msg))
            if ruta == "/catalogo":
                return self._responder(_pagina("Catálogo (editable)", _vista_catalogo(), msg))
            if ruta == "/catalogo/receta":
                nombre = (q.get("nombre") or [""])[0]
                return self._responder(_pagina(f"Receta: {nombre}", _vista_receta(nombre), msg))
        except Exception as e:  # noqa: BLE001
            return self._responder(_pagina("Error", f"<p class=hint>{html.escape(type(e).__name__)}: {html.escape(str(e))}</p>"), 500)
        return self._responder(_pagina("No encontrado", "<p>Ruta no encontrada.</p>"), 404)

    def do_POST(self):  # noqa: N802
        if not self._auth_ok():
            return self._pide_auth()
        ruta = urllib.parse.urlparse(self.path).path
        f = self._form()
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
                from src.config import usuarios  # noqa: PLC0415
                usuarios.crear(f.get("usuario", ""), f.get("clave", ""), f.get("rol", "user"))
                return self._redirect("/usuarios", "Usuario creado.")
            if ruta == "/usuarios/reset":
                from src.config import usuarios  # noqa: PLC0415
                usuarios.resetear_clave(f.get("usuario", ""), f.get("clave", ""))
                return self._redirect("/usuarios", "Clave reseteada.")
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
    if not (USER and PASS):
        print("[admin] ADMIN_USER/ADMIN_PASS (o MONITOR_USER/MONITOR_PASS) sin definir: la app exige Basic Auth.")
    print(f"Admin en http://{HOST}:{PORT} (Basic Auth; CRUD de datos configurables)")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
