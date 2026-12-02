# --8<-- encabezado-grupo
# Archivo: tests/test_usuarios_bootstrap.py
# Objetivo: Cubrir el alta de usuarios desde el entorno, sobre todo que NUNCA cambie una clave existente.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261202
# Última modificación: 20261202
# --8<-- fin-encabezado-grupo

"""Lo que este script no puede hacer nunca es **pisar la clave de alguien**: la corre el PM sobre
la tabla de producción, donde ya hay cuentas con claves que sus dueños eligieron.

La prueba central es `test_no_toca_la_clave_de_un_usuario_que_ya_existe`. La segunda en importancia
es que sea **idempotente**: correrlo dos veces no debe cambiar nada, porque va a correrse en cada
despliegue.

Sin red y sin tocar la tabla real: `usuarios` se reemplaza por un doble en memoria.
"""
import pytest

from tools import usuarios_bootstrap as boot


class TablaFalsa:
    def __init__(self, filas=None):
        self.filas = dict(filas or {})            # usuario -> rol
        self.claves: dict[str, str] = {u: "la-suya" for u in self.filas}
        self.cambiar = dict.fromkeys(self.filas, 0)

    def existe(self, u):
        return u in self.filas

    def listar(self):
        return [{"usuario": u, "rol": r, "debe_cambiar": self.cambiar.get(u, 0), "ts": ""}
                for u, r in sorted(self.filas.items())]

    def crear(self, u, clave, rol="user", debe_cambiar=1):
        self.filas[u] = rol; self.claves[u] = clave; self.cambiar[u] = debe_cambiar

    def asegurar(self, u, clave, rol="user", debe_cambiar=0):
        if not u or not clave or self.existe(u):
            return False
        self.crear(u, clave, rol, debe_cambiar)
        return True

    def cambiar_rol(self, u, rol):
        if u not in self.filas:
            return False
        self.filas[u] = rol
        return True


@pytest.fixture
def tabla(monkeypatch):
    t = TablaFalsa({"ezequiel": "admin", "gustavo": "user", "fabio": "user", "jose": "user"})
    monkeypatch.setattr(boot, "usuarios", t)
    for v in ("MONITOR_USER", "MONITOR_PASS", "USUARIOS_ADMIN", "USUARIOS_LECTORES",
              "USUARIO_PRUEBA_VENDEDOR", "CLAVE_PRUEBA_VENDEDOR",
              "USUARIO_PRUEBA_COMPRADOR", "CLAVE_PRUEBA_COMPRADOR"):
        monkeypatch.delenv(v, raising=False)
    return t


# --- lo que no puede pasar ----------------------------------------------------------------------
def test_no_toca_la_clave_de_un_usuario_que_ya_existe(tabla, monkeypatch):
    """LA prueba de este script. Se corre sobre la tabla real, con claves que eligió cada persona."""
    monkeypatch.setenv("MONITOR_USER", "gustavo")          # a propósito: un usuario que ya está
    monkeypatch.setenv("MONITOR_PASS", "otra-clave")
    boot.aplicar()
    assert tabla.claves["gustavo"] == "la-suya", "la clave del usuario existente no se toca"
    assert tabla.cambiar["gustavo"] == 0, "ni se le exige cambiarla de nuevo"


def test_subir_a_admin_no_cambia_la_clave(tabla, monkeypatch):
    monkeypatch.setenv("USUARIOS_ADMIN", "gustavo,fabio")
    boot.aplicar()
    assert tabla.filas["gustavo"] == "admin" and tabla.filas["fabio"] == "admin"
    assert tabla.claves["gustavo"] == "la-suya" and tabla.claves["fabio"] == "la-suya"
    assert tabla.filas["jose"] == "user", "a quien no se listó no se le toca el rol"


def test_es_idempotente(tabla, monkeypatch):
    """Va a correrse en cada despliegue: la segunda vez no debe cambiar nada."""
    monkeypatch.setenv("MONITOR_USER", "monitor")
    monkeypatch.setenv("MONITOR_PASS", "la-del-monitor")
    monkeypatch.setenv("USUARIOS_ADMIN", "gustavo")
    boot.aplicar()
    estado = (dict(tabla.filas), dict(tabla.claves), dict(tabla.cambiar))
    acciones = boot.aplicar()
    assert (tabla.filas, tabla.claves, tabla.cambiar) == estado
    assert any("ya existe" in a for a in acciones) and any("ya es admin" in a for a in acciones)


def test_ninguna_accion_revela_una_clave(tabla, monkeypatch):
    """Las acciones se imprimen y van a la bitácora: no pueden llevar secretos."""
    monkeypatch.setenv("MONITOR_USER", "monitor")
    monkeypatch.setenv("MONITOR_PASS", "secreto-del-monitor")
    monkeypatch.setenv("USUARIO_PRUEBA_VENDEDOR", "vendedor")
    monkeypatch.setenv("CLAVE_PRUEBA_VENDEDOR", "secreto-de-prueba")
    texto = " ".join(boot.aplicar())
    assert "secreto-del-monitor" not in texto
    assert "secreto-de-prueba" not in texto


# --- el alta del monitor ------------------------------------------------------------------------
def test_el_monitor_entra_como_admin_con_su_clave_actual(tabla, monkeypatch):
    """Es lo que evita que el PM pierda el monitor al unificar el login."""
    monkeypatch.setenv("MONITOR_USER", "monitor")
    monkeypatch.setenv("MONITOR_PASS", "la-que-ya-usaba")
    boot.aplicar()
    assert tabla.filas["monitor"] == "admin"
    assert tabla.claves["monitor"] == "la-que-ya-usaba"
    assert tabla.cambiar["monitor"] == 0, "es una credencial en uso, no una clave a estrenar"


def test_sin_variables_del_monitor_no_crea_nada_y_lo_dice(tabla):
    acciones = boot.aplicar()
    assert "monitor" not in tabla.filas
    assert any("sin definir" in a for a in acciones)


# --- usuarios de prueba -------------------------------------------------------------------------
def test_los_usuarios_de_prueba_nacen_con_cambio_obligatorio(tabla, monkeypatch):
    """Su clave está escrita en el entorno: hay que estrenarla al entrar."""
    monkeypatch.setenv("USUARIO_PRUEBA_VENDEDOR", "vendedor")
    monkeypatch.setenv("CLAVE_PRUEBA_VENDEDOR", "inicial-1")
    monkeypatch.setenv("USUARIO_PRUEBA_COMPRADOR", "comprador")
    monkeypatch.setenv("CLAVE_PRUEBA_COMPRADOR", "inicial-2")
    boot.aplicar()
    for u in ("vendedor", "comprador"):
        assert tabla.filas[u] == "user", "privilegio mínimo: en el dominio son vendedores"
        assert tabla.cambiar[u] == 1


def test_a_quien_no_esta_en_la_tabla_no_lo_sube_y_avisa(tabla, monkeypatch):
    monkeypatch.setenv("USUARIOS_ADMIN", "fantasma")
    acciones = boot.aplicar()
    assert "fantasma" not in tabla.filas
    assert any("no existe" in a and "fantasma" in a for a in acciones)


def test_simular_no_escribe(tabla, monkeypatch):
    monkeypatch.setenv("MONITOR_USER", "monitor")
    monkeypatch.setenv("MONITOR_PASS", "x")
    monkeypatch.setenv("USUARIOS_ADMIN", "gustavo")
    acciones = boot.aplicar(simular=True)
    assert "monitor" not in tabla.filas
    assert tabla.filas["gustavo"] == "user"
    assert all(a.startswith("[simulado]") for a in acciones)


def test_pone_lectores_sin_tocar_sus_claves(tabla, monkeypatch):
    """Los profesores: ven el monitor y la administracion, no accionan, y su clave no se toca."""
    monkeypatch.setenv("USUARIOS_LECTORES", "jose,gustavo")
    boot.aplicar()
    assert tabla.filas["jose"] == "lector" and tabla.filas["gustavo"] == "lector"
    assert tabla.claves["jose"] == "la-suya" and tabla.claves["gustavo"] == "la-suya"
    assert tabla.filas["fabio"] == "user", "a quien no se listo no se le toca el rol"


def test_admin_y_lector_conviven_en_la_misma_corrida(tabla, monkeypatch):
    monkeypatch.setenv("USUARIOS_ADMIN", "gustavo")
    monkeypatch.setenv("USUARIOS_LECTORES", "jose")
    boot.aplicar()
    assert tabla.filas["gustavo"] == "admin" and tabla.filas["jose"] == "lector"


def test_poner_lectores_tambien_es_idempotente(tabla, monkeypatch):
    monkeypatch.setenv("USUARIOS_LECTORES", "jose")
    boot.aplicar()
    acciones = boot.aplicar()
    assert tabla.filas["jose"] == "lector"
    assert any("ya es lector" in a for a in acciones)
