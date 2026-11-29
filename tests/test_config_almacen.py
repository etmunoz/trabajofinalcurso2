# --8<-- encabezado-grupo
# Archivo: tests/test_config_almacen.py
# Objetivo: Cubrir el almacén PostgreSQL+InMem y sus consumidores (ajustes, estado, usuarios/login) sin PostgreSQL.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261128
# Última modificación: 20261128
# --8<-- fin-encabezado-grupo
"""Pruebas del helper `src/config/almacen.py` y de los tres stores que lo usan.

`almacen.conn()` es la pieza en la que se apoyan la config, el estado de Gemini y el **login** desde el
Hito 2 (PostgreSQL primario + InMem fallback, sin SQLite en disco). Sin `PG_DSN` —que es lo que fuerza
`tests/conftest.py`— debe caer al **fallback InMem** y seguir funcionando: eso es justamente la
"tolerancia total" que declara el ADR-0001, así que aquí se verifica el camino degradado.
"""
from __future__ import annotations

from src.config import ajustes, almacen, estado, usuarios

PREFIJO = "zz-prueba"      # nombres de fila propios de la prueba
TABLA = "zz_prueba_tabla"  # identificador SQL válido (sin guiones) para el DDL de prueba


# --- el helper ----------------------------------------------------------------------------------
def test_sin_pg_dsn_el_backend_es_el_fallback_inmem():
    """Sin PostgreSQL alcanzable, el almacén degrada a InMem en vez de romperse (ADR-0001)."""
    assert almacen.backend() == "mem"


def test_conn_crea_su_ddl_y_traduce_placeholders():
    """`conn()` aplica el DDL (idempotente) y traduce los `%s` de psycopg al `?` de InMem."""
    ddl = [f"CREATE TABLE IF NOT EXISTS {TABLA} (k TEXT PRIMARY KEY, v TEXT)"]
    with almacen.conn(ddl, TABLA) as db:
        db.execute(f"INSERT INTO {TABLA} (k, v) VALUES (%s,%s)", ("uno", "1"))
    with almacen.conn(ddl, TABLA) as db:  # el InMem persiste durante el proceso
        assert db.execute(f"SELECT v FROM {TABLA} WHERE k=%s", ("uno",)).fetchone()["v"] == "1"


# --- ajustes (almacén de config) ----------------------------------------------------------------
def test_ajustes_guarda_y_lee_una_clave_permitida():
    assert ajustes.set("RAG_BACKEND", "local") is True
    assert ajustes.get("RAG_BACKEND") == "local"


def test_ajustes_rechaza_clave_fuera_de_la_allowlist():
    """Allowlist: el almacén de config no acepta cualquier clave (defensa del /config del monitor)."""
    assert ajustes.set("CLAVE_INVENTADA", "x") is False
    assert ajustes.get("CLAVE_INVENTADA") is None


def test_ajustes_rechaza_valor_vacio():
    assert ajustes.set("API_KEY", "") is False


def test_estados_no_expone_los_valores():
    """`estados()` dice si cada clave está definida, nunca su valor (no filtrar secretos)."""
    ajustes.set("API_KEY", "valor-secreto-de-prueba")
    est = ajustes.estados()
    assert est["API_KEY"] is True
    assert "valor-secreto-de-prueba" not in str(est)


# --- estado de Gemini ---------------------------------------------------------------------------
def test_estado_gemini_ida_y_vuelta():
    estado.set_gemini(False, "cuota agotada")
    g = estado.gemini()
    assert g["ok"] is False and "cuota" in g["detalle"]
    estado.set_gemini(True, "ok")
    assert estado.gemini()["ok"] is True


def test_es_cuota_reconoce_el_error_de_cuota():
    assert estado.es_cuota("429 RESOURCE_EXHAUSTED: quota exceeded") is True
    assert estado.es_cuota("timeout de lectura") is False


# --- usuarios / login (PBKDF2) ------------------------------------------------------------------
def test_crear_y_verificar_clave():
    u = f"{PREFIJO}-user"
    usuarios.crear(u, "clave-larga-1", rol="user")
    assert usuarios.verificar(u, "clave-larga-1") is True
    assert usuarios.verificar(u, "clave-equivocada") is False
    assert usuarios.verificar(f"{PREFIJO}-no-existe", "x") is False


def test_la_clave_no_se_guarda_en_claro():
    """El store guarda salt+hash PBKDF2, nunca la clave."""
    u = f"{PREFIJO}-hash"
    secreta = "clave-que-no-debe-aparecer"
    usuarios.crear(u, secreta)
    assert secreta not in str(usuarios.listar())


def test_cambio_obligatorio_al_primer_ingreso_y_su_quite():
    u = f"{PREFIJO}-cambio"
    usuarios.crear(u, "inicial-1", debe_cambiar=1)
    assert usuarios.debe_cambiar(u) is True
    assert usuarios.cambiar_clave(u, "nueva-clave-1") is True
    assert usuarios.debe_cambiar(u) is False
    assert usuarios.verificar(u, "nueva-clave-1") is True
    assert usuarios.verificar(u, "inicial-1") is False


def test_reset_por_admin_vuelve_a_exigir_cambio():
    u = f"{PREFIJO}-reset"
    usuarios.crear(u, "inicial-1", debe_cambiar=0)
    assert usuarios.resetear_clave(u, "reseteada-1") is True
    assert usuarios.debe_cambiar(u) is True


def test_clave_demasiado_corta_se_rechaza():
    u = f"{PREFIJO}-corta"
    usuarios.crear(u, "inicial-1")
    assert usuarios.cambiar_clave(u, "abc") is False
    assert usuarios.resetear_clave(u, "abc") is False
    assert usuarios.verificar(u, "inicial-1") is True  # la original sigue valiendo


def test_rol_admin_se_distingue():
    usuarios.crear(f"{PREFIJO}-jefe", "clave-larga-1", rol="admin")
    usuarios.crear(f"{PREFIJO}-peon", "clave-larga-1", rol="user")
    assert usuarios.es_admin(f"{PREFIJO}-jefe") is True
    assert usuarios.es_admin(f"{PREFIJO}-peon") is False


def test_seed_solo_siembra_si_la_tabla_esta_vacia():
    """Con usuarios ya creados, `seed` no vuelve a sembrar (no pisa claves existentes)."""
    usuarios.crear(f"{PREFIJO}-ocupa", "clave-larga-1")
    assert usuarios.hay_usuarios() is True
    assert usuarios.seed([f"{PREFIJO}-a", f"{PREFIJO}-b"], "clave-inicial-1") is False
