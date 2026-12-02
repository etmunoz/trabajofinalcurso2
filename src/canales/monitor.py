# --8<-- encabezado-grupo
# Archivo: src/canales/monitor.py
# Objetivo: Monitor/backoffice: ejecuciones del agente principal, aprobación humana de pedidos, accesos, despachos, destinatarios, historial, estado Gemini y config web de secretos.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261117 1629
# Última modificación: 20261202
# --8<-- fin-encabezado-grupo

"""Monitor/backoffice de operación (stdlib http.server, **login por sesión**).

Autentica contra la **única tabla de usuarios** del proyecto (`src/config/usuarios.py`), la misma
del chat y de la administración: ver `src/canales/sesion.py`. Entran los roles **admin** y
**supervisor**; `/config`, que escribe secretos, **solo admin**.

Antes usaba Basic Auth con una credencial compartida (`MONITOR_USER`/`MONITOR_PASS`) que además
servía para la app de administración. El cambio tiene un efecto que importa más que el login:
**quien aprueba un pedido es el usuario conectado**, no el valor de `SUPERVISOR_USUARIO`, así que
la aprobación humana queda a nombre de una persona real. Sigue fijada por el servidor, nunca por
el formulario.

Vistas: `/` (panel: pedidos pendientes con Aprobar/Rechazar → gateway `POST /aprobar`, cotizaciones, registro
`ejecuciones` del agente principal, estado de la clave Gemini, accesos 200/401, despachos, allowlist, historial) y
`/config` (ingreso ALTERNATIVO de secretos por web: GOOGLE_API_KEY, API_KEY, SMTP_PASS; el .env tiene
prioridad). Cambiar la GOOGLE_API_KEY requiere reiniciar tfc2-langgraph y tfc2-api para aplicar.
"""
from __future__ import annotations

import hmac
import html as _html
import os
import secrets
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.canales import sesion
from src.canales import vistas_traza as vistas
from src.observabilidad import traza
from src.config import ajustes, estado, usuarios
from src.memoria import bd as memoria

HOST = os.environ.get("MONITOR_HOST", "127.0.0.1")
PORT = int(os.environ.get("MONITOR_PORT", "8822"))
API_BASE = os.environ.get("API_BASE", "http://127.0.0.1:8820").rstrip("/")
# `Secure` se apaga solo para desarrollo en HTTP local: el navegador descarta una cookie Secure
# servida sin TLS y nadie podría entrar. En la VPS va detrás del proxy HTTPS, así que queda en 1.
COOKIE_SEGURA = os.environ.get("COOKIE_SEGURA", "1") != "0"
SESIONES = sesion.Sesiones("tfc2mon")
# Basic Auth viaja sola en peticiones cruzadas: todo POST exige este token, que solo ve quien carga el panel.
# shortcut: un token por proceso (se renueva al reiniciar el monitor), por sesión si llegan varias cuentas.
CSRF = secrets.token_urlsafe(32)


def _puede_accionar(usuario: str) -> bool:
    """Objetivo: decir si el usuario puede APROBAR o cambiar algo, no solo mirar.
    Entradas: usuario (str). Salida: bool."""
    return sesion.autorizado(usuario, sesion.ROLES_ACTUAR_MONITOR)


def _campo_csrf() -> str:
    """Objetivo: input oculto con el token CSRF para los formularios POST. Salida: HTML."""
    return f"<input type=hidden name=csrf value={CSRF}>"


def _csrf_ok(datos: dict) -> bool:
    """Objetivo: validar el token CSRF de un POST. Entrada: formulario parseado (parse_qs). Salida: bool."""
    return hmac.compare_digest((datos.get("csrf", [""])[0] or "").encode(), CSRF.encode())

_ESTILO = """<style>
 body{font-family:-apple-system,Segoe UI,Roboto,Arial,sans-serif;max-width:960px;margin:0 auto;padding:16px;color:#222;background:#fafafa}
 h1{font-size:20px} h2{font-size:16px;margin-top:26px} a{color:#0a7}
 .cards{display:flex;gap:12px;flex-wrap:wrap} .card{background:#fff;border:1px solid #e3e3e3;border-radius:10px;padding:12px 16px;min-width:120px}
 .card b{font-size:24px;display:block} .ok{color:#0a6} .no{color:#c0392b}
 table{border-collapse:collapse;width:100%;background:#fff;margin-top:8px;font-size:13px}
 th,td{border:1px solid #e3e3e3;padding:6px 8px;text-align:left} th{background:#f3f3f3}
 .vacio{color:#999;text-align:center} .foot{color:#999;font-size:12px;margin-top:24px}
 form.cfg{background:#fff;border:1px solid #e3e3e3;border-radius:10px;padding:16px;max-width:520px}
 form.cfg label{display:block;margin:12px 0 4px} form.cfg input{width:100%;box-sizing:border-box;padding:9px;border:1px solid #ccc;border-radius:8px}
 form.cfg button{margin-top:14px;padding:10px 16px;border:0;border-radius:8px;background:#0b5;color:#fff;cursor:pointer}
 .aviso{background:#dff3e6;color:#0a6;padding:10px 12px;border-radius:8px;margin:10px 0}
 .nota{background:#fff8e1;color:#8a6d00;padding:10px 12px;border-radius:8px;margin:10px 0;font-size:13px}
</style>"""


def _banner_gemini() -> str:
    g = estado.gemini()
    ts = g.get("ts") or ""
    if g["ok"] is True:
        return f'<div class="aviso">Clave Gemini: OK <span style="color:#888">({ts})</span></div>'
    if g["ok"] is False:
        det = _html.escape(g.get("detalle") or "error")
        return f'<div class="nota" style="background:#fdecea;color:#c0392b">&#9888; Clave Gemini: {det} desde {ts}. Renueva o cambia la clave en Configuracion.</div>'
    return '<div class="nota">Clave Gemini: sin uso aun.</div>'


def _tabla(cols, filas, claves) -> str:
    th = "".join(f"<th>{_html.escape(c)}</th>" for c in cols)
    if not filas:
        return f"<table><tr>{th}</tr><tr><td colspan={len(cols)} class=vacio>&mdash; sin registros &mdash;</td></tr></table>"
    trs = ""
    for f in filas:
        trs += "<tr>" + "".join(f"<td>{_html.escape(str(f.get(k, '')))}</td>" for k in claves) + "</tr>"
    return f"<table><tr>{th}</tr>{trs}</table>"


def _seccion_catering(aviso: str = "", usuario: str = "", puede_accionar: bool = True) -> str:
    """Objetivo: bloques del agente principal: pedidos pendientes (con aprobar/rechazar), cotizaciones y el
    registro `ejecuciones` (qué flujo corrió y cómo terminó). Salida: HTML."""
    from src.agente_catering import registro  # noqa: PLC0415

    try:
        pend = registro.cotizaciones("pendiente_aprobacion")
        cots = registro.cotizaciones(n=20)
        ejec = registro.ejecuciones(40)
    except Exception as e:  # noqa: BLE001
        return f"<div class=aviso>Registro del catering no disponible ({_html.escape(type(e).__name__)}).</div>"
    filas = ""
    for c in pend:
        # Un lector ve el pedido pendiente y su motivo —que es lo que hay que revisar— pero no los
        # botones: aprobar cambia el estado de un pedido real.
        decision = (f"<form method=post action=aprobar style='display:flex;gap:6px'>"
                    f"<input type=hidden name=id value={c['id']}>{_campo_csrf()}"
                    f"<button name=aprobado value=1>Aprobar</button>"
                    f"<button name=aprobado value=0>Rechazar</button></form>"
                    if puede_accionar else "<span class=nota>solo lectura</span>")
        filas += (f"<tr><td>{c['id']}</td><td>{_html.escape(str(c['usuario']))}</td><td>{c['total']}</td>"
                  f"<td>{c['descuento']}</td><td>{_html.escape(str(c['motivo'] or ''))}</td>"
                  f"<td>{decision}</td></tr>")
    # Quien decide es quien está conectado: la aprobación queda a nombre de una persona real.
    if not puede_accionar:
        firma = (f"<p class=nota>Entraste como <b>{_html.escape(usuario)}</b>, con permiso de "
                 f"<b>solo lectura</b>: puedes recorrer todo el monitor, y no aprobar ni cambiar nada.</p>")
    elif usuario:
        firma = f"<p class=nota>Decides como <b>{_html.escape(usuario)}</b>, el usuario con el que entraste.</p>"
    else:
        firma = "<p class=nota>Inicia sesion para poder aprobar.</p>"
    tabla_pend = firma + (f"<table><tr><th>N°</th><th>Vendedor</th><th>Total</th><th>Desc. %</th><th>Motivo</th><th>Decisión</th></tr>"
                  f"{filas or '<tr><td colspan=6 class=vacio>&mdash; sin pedidos pendientes &mdash;</td></tr>'}</table>")
    return f"""{aviso}
<h2>Pedidos pendientes de aprobación (control humano)</h2>
{tabla_pend}
<h2>Cotizaciones y pedidos</h2>
{_tabla(['N°','Usuario','Total','Desc. %','Estado','Motivo','Aprobado por','Versión','Fecha'], cots, ['id','usuario','total','descuento','estado','motivo','aprobado_por','version','ts'])}
<h2>Ejecuciones del agente principal (registro)</h2>
{_tabla(['id_ejecucion','Fecha','Usuario','Rol','Intención','Desenlace','Herramientas','Delegaciones','Reglas clima','Modelo','ms','Ruta'], ejec, ['id','ts','usuario','rol','intencion','desenlace','herramientas','delegaciones','reglas_clima','modelo_usado','duracion_ms','ruta'])}"""


def _aprobar_via_gateway(idc: str, aprobado: bool, supervisor: str) -> str:
    """Objetivo: enviar la decisión humana al gateway (`POST /aprobar`, X-API-Key + X-Usuario supervisor).
    Salida: aviso HTML con el resultado."""
    import json  # noqa: PLC0415
    import urllib.error  # noqa: PLC0415
    import urllib.request  # noqa: PLC0415

    req = urllib.request.Request(f"{API_BASE}/aprobar", method="POST",
                                 data=json.dumps({"id_cotizacion": int(idc), "aprobado": aprobado}).encode(),
                                 headers={"Content-Type": "application/json", "X-API-Key": os.environ.get("API_KEY", ""),
                                          "X-Usuario": supervisor})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.loads(r.read().decode() or "{}")
        txt = f"Pedido {idc}: {d.get('estado') or d.get('error')}"
    except urllib.error.HTTPError as e:
        txt = f"Pedido {idc}: rechazado por el gateway ({e.code}: {e.read().decode()[:120]})"
    except Exception as e:  # noqa: BLE001
        txt = f"Pedido {idc}: gateway no disponible ({type(e).__name__})"
    return f"<div class=aviso>{_html.escape(txt)}</div>"


def _pagina_obs(titulo: str, cuerpo: str, usuario: str = "", puede_accionar: bool = True) -> bytes:
    """Objetivo: enmarcar una vista de observabilidad con el encabezado y el estilo del monitor, en
    vez de tener dos plantillas que mantener.
    Entradas: titulo (str), cuerpo (str) HTML de la vista, usuario (str), puede_accionar (bool).
    Salida: bytes — la página."""
    marca = "" if puede_accionar else " <span class=nota style='padding:2px 8px'>solo lectura</span>"
    return (f"<!doctype html><html lang=es><head><meta charset=utf-8>"
            f"<meta name=viewport content='width=device-width,initial-scale=1'>"
            f"<title>{_html.escape(titulo)} &middot; Monitor</title>{_ESTILO}{vistas.ESTILO}</head><body>"
            f"<h1>{_html.escape(titulo)} &mdash; Catering Sabores de Chile</h1>"
            f'<p><a href=".">&larr; Panel</a> &middot; <a href="ejecuciones">Ejecuciones</a>'
            f' &middot; <a href="lentitud">Lentitud</a> &middot; <a href="externos">Externos</a>'
            f' &middot; <a href="auditoria">Auditoría</a> &middot; '
            f'<span class=sub>sesion: <b>{_html.escape(usuario)}</b></span>{marca}</p>'
            f"<main>{cuerpo}</main>"
            f'<p class=foot>Observabilidad del agente &middot; la traza se poda sola; la auditoría no.</p>'
            f"</body></html>").encode()


def _pagina_panel(aviso: str = "", usuario: str = "", puede_accionar: bool = True) -> bytes:
    r = memoria.resumen_accesos()
    dest = memoria.listar_destinatarios(solo_activos=False)
    html = f"""<!doctype html><html lang=es><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>Monitor &middot; Sabores de Chile</title>{_ESTILO}{vistas.ESTILO}</head><body>
<h1>Monitor de operacion &mdash; Catering Sabores de Chile</h1>
<p>{'<a href="config">&#9881; Configuracion (claves por web)</a> &middot; ' if puede_accionar else ''}<span class=nota>sesion: <b>{_html.escape(usuario)}</b>{'' if puede_accionar else ' (solo lectura)'}</span> &middot; <form method=post action="logout" style="display:inline">{_campo_csrf()}<button style="padding:2px 8px;font-size:12px">Salir</button></form></p>
{_banner_gemini()}
{vistas.resumen()}
<div class=cards>
  <div class=card>Accesos<b>{r['total']}</b></div>
  <div class=card>Permitidos<b class=ok>{r['permitido']}</b></div>
  <div class=card>Rechazados (401)<b class=no>{r['rechazado']}</b></div>
  <div class=card>Destinatarios<b>{len(dest)}</b></div>
</div>
{_seccion_catering(aviso, usuario, puede_accionar)}
<h2>Accesos al gateway (recientes)</h2>
{_tabla(['Fecha','Metodo','Ruta','Status','API_KEY'], memoria.accesos(40), ['ts','metodo','ruta','status','con_api_key'])}
<h2>Despachos de correo</h2>
{_tabla(['Fecha','Destinatario','Asunto','Estado'], memoria.despachos(40), ['ts','destinatario','asunto','estado'])}
<h2>Destinatarios (allowlist)</h2>
{_tabla(['Correo','Nombre','Activo','Alta'], dest, ['correo','nombre','activo','alta_ts'])}
<h2>Eventos de usuario (sesiones)</h2>
{_tabla(['Fecha','Usuario','Evento'], memoria.eventos(40), ['ts','usuario','evento'])}
<h2>Historial de conversacion (reciente)</h2>
{_tabla(['Fecha','Sesion','Rol','Agente','Contenido'], memoria.historial_reciente(30), ['ts','sesion','rol','agente','contenido'])}
<p class=foot>fail2ban se gestiona a nivel de servidor (requiere administrador). Horas en America/Santiago.</p>
</body></html>"""
    return html.encode()


def _pagina_config(guardado: bool = False) -> bytes:
    est = ajustes.estados()

    def badge(k):
        if os.environ.get(k):
            return '<span class=ok>definida en .env (prioritaria)</span>'
        return '<span class=ok>definida por web</span>' if est.get(k) else '<span class=no>no definida</span>'

    aviso = '<div class=aviso>Ajustes guardados. Reinicia <code>tfc2-langgraph</code> y <code>tfc2-api</code> para aplicar.</div>' if guardado else ''
    html = f"""<!doctype html><html lang=es><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>Configuracion &middot; Sabores de Chile</title>{_ESTILO}</head><body>
<h1>Configuracion &mdash; claves por web</h1>
<p><a href=".">&larr; Volver al panel</a></p>
{_banner_gemini()}
{aviso}
<p class=nota>Ingreso <b>alternativo</b> de secretos. Si una clave ya esta en el <code>.env</code> del servicio, esa <b>tiene prioridad</b>. Deja un campo vacio para no cambiarlo.</p>
<form class=cfg method=post action=config>
  {_campo_csrf()}
  <label>GOOGLE_API_KEY &mdash; estado: {badge('GOOGLE_API_KEY')}</label>
  <input type=password name=google_api_key autocomplete=off placeholder="pegar clave de Gemini">
  <label>API_KEY (gateway) &mdash; estado: {badge('API_KEY')}</label>
  <input type=password name=api_key autocomplete=off placeholder="(opcional)">
  <label>SMTP_PASS (buzon) &mdash; estado: {badge('SMTP_PASS')}</label>
  <input type=password name=smtp_pass autocomplete=off placeholder="(opcional)">
  <button type=submit>Guardar</button>
</form>
</body></html>"""
    return html.encode()


class Handler(BaseHTTPRequestHandler):
    server_version = "tfc2"   # no revelar BaseHTTP/Python en la cabecera Server
    sys_version = ""

    def _html(self, code, body, cookie: str | None = None):
        self.send_response(code); self.send_header("Content-Type", "text/html; charset=utf-8")
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

    def _redirect(self, a: str, cookie: str | None = None):
        self.send_response(303); self.send_header("Location", a)
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.send_header("Content-Length", "0"); self.end_headers()

    def _form(self) -> dict:
        n = int(self.headers.get("Content-Length", "0"))
        return urllib.parse.parse_qs(self.rfile.read(n).decode()) if n else {}

    def _sesion(self) -> str | None:
        """Objetivo: usuario conectado con permiso para VER el monitor, o None.
        El rol se relee de la tabla en CADA petición: quitarle el permiso a alguien tiene efecto
        al instante, sin esperar a que caduque su sesión. Salida: str | None."""
        u = SESIONES.usuario(self.headers)
        return u if u and sesion.autorizado(u, sesion.ROLES_VER_MONITOR) else None

    def do_GET(self):  # noqa: N802
        ruta = self.path.split("?")[0].rstrip("/") or "/"
        if ruta == "/login":
            return self._html(200, sesion.pagina_login("Ingreso · Monitor", "Monitor de operacion"))
        u = SESIONES.usuario(self.headers)
        if not u:
            return self._redirect("/login")
        if sesion.debe_estrenar_clave(u):
            return self._html(403, sesion.pagina_estrena_tu_clave(u))
        if not sesion.autorizado(u, sesion.ROLES_VER_MONITOR):
            return self._html(403, sesion.pagina_sin_permiso(u, "el monitor de operacion"))
        if ruta == "/config":
            # /config muestra y escribe secretos (GOOGLE_API_KEY, API_KEY, SMTP_PASS): solo admin.
            # Un lector no la ve: los nombres de los secretos no le aportan nada y es superficie.
            if not sesion.autorizado(u, sesion.ROLES_ADMIN):
                return self._html(403, sesion.pagina_sin_permiso(u, "la configuracion de secretos"))
            return self._html(200, _pagina_config())

        # Vistas de observabilidad (fase 4). Son de LECTURA, así que las ve también un `lector`:
        # investigar una ejecución es justo lo que un revisor necesita poder hacer.
        obs = _pagina_obs
        puede = _puede_accionar(u)
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        if ruta == "/ejecuciones":
            return self._html(200, obs("Ejecuciones", vistas.ejecuciones((q.get("estado") or [""])[0]), u, puede))
        if ruta == "/ejecucion":
            idx = (q.get("id") or [""])[0]
            return self._html(200, obs("Traza de la ejecución", vistas.ejecucion(idx), u, puede))
        if ruta == "/lentitud":
            return self._html(200, obs("Lentitud", vistas.lentitud(), u, puede))
        if ruta == "/externos":
            return self._html(200, obs("Servicios externos", vistas.externos((q.get("servicio") or [""])[0]), u, puede))
        if ruta == "/auditoria":
            return self._html(200, obs("Auditoría", vistas.auditoria(), u, puede))
        return self._html(200, _pagina_panel(usuario=u, puede_accionar=puede))

    def do_POST(self):  # noqa: N802
        ruta = self.path.split("?")[0].rstrip("/") or "/"
        if ruta == "/login":
            f = self._form()
            usr = (f.get("usuario", [""])[0]).strip()
            clave = f.get("clave", [""])[0]
            if sesion.throttled(usr):
                return self._html(429, sesion.pagina_login(
                    "Ingreso · Monitor", "Monitor de operacion", "Demasiados intentos. Espera unos minutos."))
            if usuarios.verificar(usr, clave) and sesion.debe_estrenar_clave(usr):
                # La clave es correcta, pero es la INICIAL (compartida por todo el grupo). Acá no
                # hay pantalla de cambio: se manda al chat, que es donde está.
                sesion.exito(usr)
                return self._html(403, sesion.pagina_estrena_tu_clave(usr))
            if usuarios.verificar(usr, clave):
                sesion.exito(usr)
                try:
                    memoria.registrar_evento(usr, "login_monitor")
                except Exception:  # noqa: BLE001
                    pass
                return self._redirect("/", cookie=SESIONES.set_cookie(SESIONES.nueva(usr), COOKIE_SEGURA))
            sesion.fallo(usr)
            return self._html(401, sesion.pagina_login(
                "Ingreso · Monitor", "Monitor de operacion", "Usuario o clave incorrectos."))

        u = self._sesion()
        if not u:
            return self._redirect("/login")
        datos = self._form()
        # Salir es la única acción que un lector puede hacer: es su propia sesión.
        if ruta != "/logout" and not _puede_accionar(u):
            traza.registrar_auditoria(u, "monitor", ruta, "", "sin permiso para accionar", "rechazado")
            return self._html(403, sesion.pagina_solo_lectura(u, "el monitor"))
        if not _csrf_ok(datos):
            return self._html(403, b"<p>Formulario vencido o de otro sitio: recarga el panel e intenta de nuevo.</p>")
        if ruta == "/logout":
            SESIONES.cerrar(self.headers)
            return self._redirect("/login", cookie=SESIONES.borrar_cookie(COOKIE_SEGURA))
        if ruta == "/config":
            if not sesion.autorizado(u, sesion.ROLES_ADMIN):
                return self._html(403, sesion.pagina_sin_permiso(u, "la configuracion de secretos"))
            for campo, clave in {"google_api_key": "GOOGLE_API_KEY", "api_key": "API_KEY", "smtp_pass": "SMTP_PASS"}.items():
                val = (datos.get(campo, [""])[0] or "").strip()
                if val:
                    ajustes.set(clave, val)
                    # Queda QUÉ secreto se cambió y quién. Nunca el valor.
                    traza.registrar_auditoria(u, "monitor", "/config", clave, "secreto reemplazado")
            return self._html(200, _pagina_config(guardado=True))
        if ruta == "/aprobar":
            idc = datos.get("id", [""])[0]
            if not idc.isdigit():
                return self._html(400, _pagina_panel("<div class=aviso>Falta el N° de pedido.</div>", usuario=u))
            # El aprobador es el usuario CONECTADO, fijado por el servidor: nunca el formulario.
            aprobado = datos.get("aprobado", ["0"])[0] == "1"
            aviso = _aprobar_via_gateway(idc, aprobado, u)
            traza.registrar_auditoria(u, "monitor", "/aprobar", f"cotizacion {idc}",
                                      "aprobado" if aprobado else "rechazado")
            return self._html(200, _pagina_panel(aviso, usuario=u))
        return self._html(404, b"<p>no encontrado</p>")

    def log_message(self, *a):
        return


def main() -> None:
    print(f"Monitor en http://{HOST}:{PORT} (login por sesion con los usuarios del sistema; / panel y /config)")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
