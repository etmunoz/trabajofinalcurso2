# --8<-- encabezado-grupo
# Archivo: tests/test_arranque_servicios.py
# Objetivo: Humo de arranque: que main() de cada canal llegue a servir, sin NameError ni variables muertas.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261202
# Última modificación: 20261202
# --8<-- fin-encabezado-grupo

"""Pruebas de **arranque**, que faltaban y costaron una caída.

Al unificar el login (ADR-0004) se quitaron las constantes `USER`/`PASS` de `admin.py`, pero quedó
una comprobación `if not (USER and PASS)` dentro de `main()`. Toda la suite pasó —346 pruebas— y la
app de administración **no arrancó en producción**: `NameError`, exit 1, `activating (auto-restart)`
y el sitio en **503**.

Ninguna prueba llamaba a `main()`. Las pruebas de los canales instancian el `Handler` directamente
—que es lo correcto para probar rutas y permisos— y por eso nunca ejecutaban la función que corre
el servicio de verdad.

Estas pruebas cubren exactamente ese hueco: llaman a `main()` con el servidor sustituido, así que
se ejecuta todo lo que hay **antes** de `serve_forever()`. No prueban qué hace la app; prueban que
**puede arrancar**, que es lo que el `systemd` necesita y lo que ninguna otra prueba miraba.
"""
import pytest

from src.canales import admin, monitor


class ServidorFalso:
    """Doble de ThreadingHTTPServer: registra que se lo construyó y no sirve nada."""

    creado: list = []

    def __init__(self, direccion, handler):
        ServidorFalso.creado.append((direccion, handler))

    def serve_forever(self):
        return None


@pytest.fixture(autouse=True)
def limpiar():
    ServidorFalso.creado = []


@pytest.mark.parametrize("modulo", [admin, monitor], ids=["admin", "monitor"])
def test_main_llega_a_servir(monkeypatch, modulo):
    """Lo que se rompió: `main()` referenciaba una constante que ya no existía."""
    monkeypatch.setattr(modulo, "ThreadingHTTPServer", ServidorFalso)
    modulo.main()
    assert len(ServidorFalso.creado) == 1, "main() no llegó a construir el servidor"
    (host, puerto), handler = ServidorFalso.creado[0]
    assert handler is modulo.Handler
    assert host == "127.0.0.1", "los canales se publican solo en loopback (reglas §9)"
    assert isinstance(puerto, int) and puerto > 0


def test_el_admin_avisa_si_la_tabla_no_tiene_ningun_admin(monkeypatch, capsys):
    """Caso recuperable pero invisible: la app levanta y nadie puede entrar. Que lo diga en el log."""
    monkeypatch.setattr(admin, "ThreadingHTTPServer", ServidorFalso)
    monkeypatch.setattr(admin.usuarios, "admins", lambda: [])
    admin.main()
    assert "ningun admin" in capsys.readouterr().out


def test_con_admins_no_avisa(monkeypatch, capsys):
    monkeypatch.setattr(admin, "ThreadingHTTPServer", ServidorFalso)
    monkeypatch.setattr(admin.usuarios, "admins", lambda: ["jefa"])
    admin.main()
    assert "ningun admin" not in capsys.readouterr().out
