# --8<-- encabezado-grupo
# Archivo: tests/test_monitor_csrf.py
# Objetivo: Pruebas offline del monitor: token CSRF en todo POST y aprobador fijado por el servidor (no por el formulario).
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261130 2044
# Última modificación: 20261130 2044
# --8<-- fin-encabezado-grupo

"""El monitor usa Basic Auth, que el navegador reenvía solo en peticiones cruzadas: sin token CSRF otro sitio
podría aprobar pedidos o cambiar secretos. Y el supervisor que aprueba sale de SUPERVISOR_USUARIO, nunca del form."""
import base64
import threading
import urllib.error
import urllib.parse
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

from src.canales import monitor


@pytest.fixture
def servidor(monkeypatch):
    llamadas = []
    monkeypatch.setattr(monitor, "USER", "m")
    monkeypatch.setattr(monitor, "PASS", "clave-test")
    monkeypatch.setattr(monitor, "SUPERVISOR_USUARIO", "sup_real")
    monkeypatch.setattr(monitor, "_pagina_panel", lambda aviso="": f"panel {aviso}".encode())
    monkeypatch.setattr(monitor, "_aprobar_via_gateway", lambda idc, ok, sup: llamadas.append((idc, ok, sup)) or "ok")
    monkeypatch.setattr(monitor.ajustes, "set", lambda k, v: llamadas.append(("set", k)))
    srv = ThreadingHTTPServer(("127.0.0.1", 0), monitor.Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}", llamadas
    srv.shutdown()


def _post(base, ruta, datos):
    auth = base64.b64encode(b"m:clave-test").decode()
    req = urllib.request.Request(base + ruta, data=urllib.parse.urlencode(datos).encode(), method="POST",
                                 headers={"Authorization": f"Basic {auth}"})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code


@pytest.mark.parametrize("ruta,datos", [
    ("/aprobar", {"id": "7", "aprobado": "1"}),
    ("/aprobar", {"id": "7", "aprobado": "1", "csrf": "adivinado"}),
    ("/config", {"api_key": "robada"}),
])
def test_post_sin_token_valido_es_403_y_no_ejecuta(servidor, ruta, datos):
    base, llamadas = servidor
    assert _post(base, ruta, datos) == 403
    assert llamadas == []


def test_aprobador_lo_fija_el_servidor_no_el_formulario(servidor):
    base, llamadas = servidor
    assert _post(base, "/aprobar", {"id": "7", "aprobado": "1", "supervisor": "otro", "csrf": monitor.CSRF}) == 200
    assert llamadas == [("7", True, "sup_real")]


def test_sin_supervisor_configurado_no_aprueba(servidor, monkeypatch):
    base, llamadas = servidor
    monkeypatch.setattr(monitor, "SUPERVISOR_USUARIO", "")
    assert _post(base, "/aprobar", {"id": "7", "aprobado": "1", "csrf": monitor.CSRF}) == 400
    assert _post(base, "/aprobar", {"id": "x", "aprobado": "1", "csrf": monitor.CSRF}) == 400
    assert llamadas == []


def test_config_con_token_guarda(servidor):
    base, llamadas = servidor
    assert _post(base, "/config", {"api_key": "nueva", "csrf": monitor.CSRF}) == 200
    assert llamadas == [("set", "API_KEY")]
