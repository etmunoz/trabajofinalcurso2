# --8<-- encabezado-grupo
# Archivo: tests/test_traza.py
# Objetivo: Cubrir la traza paso a paso y que una ejecución caída o colgada deje rastro.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261202
# Última modificación: 20261202
# --8<-- fin-encabezado-grupo

"""Pruebas de la traza (fases 1 y 2 de la observabilidad).

Dos propiedades valen más que el resto y por eso están primero:

1. **La traza no puede tumbar lo observado.** Si la BD no responde, se pierde la traza y el flujo
   sigue. Un sistema de observabilidad que rompe la aplicación es peor que no tenerlo.
2. **Una ejecución que se cae o se cuelga tiene que dejar rastro.** Antes la fila se escribía en un
   nodo del final del grafo: una excepción en medio no dejaba **ninguna** fila, y justo esas son
   las que hay que investigar.

Sin red y sin tocar datos reales: el almacén local es InMem (`PG_DSN` no alcanzable en pruebas).
"""
import pytest
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.runnables import RunnableLambda
from langgraph.checkpoint.memory import InMemorySaver

from src.agente_catering import graph as G
from src.agente_catering import registro
from src.config import almacen
from src.observabilidad import traza


@pytest.fixture(autouse=True)
def limpio():
    """Cada prueba parte con la tabla de pasos vacía y sin contadores en memoria."""
    traza._ORDEN.clear()
    try:
        with almacen.conn(traza.DDL, traza._FIRMA) as db:
            db.execute("DELETE FROM pasos")
    except Exception:  # noqa: BLE001
        pass
    yield


# --- la traza no puede romper nada --------------------------------------------------------------
def test_si_la_base_falla_no_se_lanza(monkeypatch):
    """LA propiedad del módulo: perder la traza no puede costar la respuesta al usuario."""
    def explota(*a, **k):
        raise RuntimeError("almacen caido")
    monkeypatch.setattr(traza.almacen, "conn", explota)
    traza.registrar("e-1", "clasificar", "nodo", 10)          # no lanza
    assert traza.pasos_de("e-1") == []                        # tampoco al consultar
    assert traza.lentitud() == [] and traza.errores_recientes() == []
    assert traza.podar(1) == 0


def test_un_paso_sin_id_de_ejecucion_se_ignora():
    """Sin ejecución a la que colgarse, el paso no tiene sentido: no se inventa una fila huérfana."""
    traza.registrar("", "clasificar", "nodo", 10)
    assert traza.pasos_de("") == []


# --- orden y contenido ---------------------------------------------------------------------------
def test_los_pasos_quedan_en_orden():
    for n in ("guardia_entrada", "clasificar", "extraer_datos"):
        traza.registrar("e-2", n, "nodo", 5)
    assert [(p["orden"], p["nombre"]) for p in traza.pasos_de("e-2")] == [
        (1, "guardia_entrada"), (2, "clasificar"), (3, "extraer_datos")]


def test_dos_ejecuciones_llevan_ordenes_independientes():
    traza.registrar("a", "uno", "nodo", 1)
    traza.registrar("b", "uno", "nodo", 1)
    traza.registrar("a", "dos", "nodo", 1)
    assert [p["orden"] for p in traza.pasos_de("a")] == [1, 2]
    assert [p["orden"] for p in traza.pasos_de("b")] == [1]


def test_el_detalle_se_recorta_para_no_guardar_un_volcado():
    traza.registrar("e-3", "costear_menu", "herramienta", 1, "error", "x" * 5000)
    assert len(traza.pasos_de("e-3")[0]["detalle"]) == traza.MAX_DETALLE


# --- cronometrar ---------------------------------------------------------------------------------
def test_cronometrar_anota_el_paso_y_devuelve_lo_mismo():
    def nodo(estado):
        return {"ruta": ["x"]}
    envuelto = traza.cronometrar(nodo)
    assert envuelto.__name__ == "nodo", "LangGraph nombra el nodo con __name__"
    assert envuelto({"id_ejecucion": "e-4"}) == {"ruta": ["x"]}
    p = traza.pasos_de("e-4")[0]
    assert p["nombre"] == "nodo" and p["tipo"] == "nodo" and p["resultado"] == "ok"


def test_cronometrar_anota_el_error_y_LO_VUELVE_A_LANZAR():
    """Clave: la traza observa, no decide. Si tragara la excepción cambiaría el flujo del grafo."""
    def nodo(estado):
        raise ValueError("sin platos")
    with pytest.raises(ValueError, match="sin platos"):
        traza.cronometrar(nodo)({"id_ejecucion": "e-5"})
    p = traza.pasos_de("e-5")[0]
    assert p["resultado"] == "error" and "ValueError: sin platos" in p["detalle"]


def test_cronometrar_mide_de_verdad(monkeypatch):
    relojes = iter([0.0, 0.25])
    monkeypatch.setattr(traza.time, "perf_counter", lambda: next(relojes))
    traza.cronometrar(lambda e: None)({"id_ejecucion": "e-6"})
    assert traza.pasos_de("e-6")[0]["ms"] == 250


def test_cerrar_olvida_el_contador():
    traza.registrar("e-7", "uno", "nodo", 1)
    assert "e-7" in traza._ORDEN
    traza.cerrar("e-7")
    assert "e-7" not in traza._ORDEN, "el diccionario no puede crecer sin techo"


# --- lentitud ------------------------------------------------------------------------------------
@pytest.mark.parametrize(("valores", "p", "esperado"), [
    ([], 0.5, 0), ([7], 0.95, 7), ([1, 2, 3], 0.5, 2), ([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 0.95, 10),
])
def test_percentil(valores, p, esperado):
    assert traza._percentil(valores, p) == esperado


def test_lentitud_agrupa_por_paso_y_ordena_por_p95():
    for ms in (10, 20, 30):
        traza.registrar("e-8", "rapido", "nodo", ms)
    for ms in (900, 1000, 1100):
        traza.registrar("e-8", "lento", "herramienta", ms)
    traza.registrar("e-8", "lento", "herramienta", 50, "error", "boom")
    filas = traza.lentitud()
    assert [f["nombre"] for f in filas][0] == "lento", "lo lento va primero"
    lento = filas[0]
    assert lento["veces"] == 4 and lento["errores"] == 1 and lento["max"] == 1100
    assert lento["tipo"] == "herramienta"


def test_errores_recientes_solo_trae_errores():
    traza.registrar("e-9", "ok1", "nodo", 1)
    traza.registrar("e-9", "falla", "herramienta", 1, "error", "TimeoutError")
    assert [e["nombre"] for e in traza.errores_recientes()] == ["falla"]


# --- fase 2: una caída o un cuelgue dejan rastro ------------------------------------------------
def test_una_ejecucion_abierta_queda_en_curso():
    registro.abrir_ejecucion("x-10", "ana", "vendedor", "h1", "cotiza algo")
    fila = next(e for e in registro.ejecuciones(50) if e["id"] == "x-10")
    assert fila["estado"] == "en_curso" and fila["desenlace"] == "en_curso"
    assert fila["pregunta"] == "cotiza algo"


def test_cerrarla_completa_la_misma_fila_y_no_crea_otra():
    registro.abrir_ejecucion("x-11", "ana", "vendedor", "h1", "p")
    registro.registrar_ejecucion({"id": "x-11", "intencion": "cotizar", "desenlace": "ok",
                                  "duracion_ms": 1234, "ruta": ["a", "b"]})
    filas = [e for e in registro.ejecuciones(50) if e["id"] == "x-11"]
    assert len(filas) == 1, "una ejecución, una fila"
    assert filas[0]["estado"] == "terminada" and filas[0]["duracion_ms"] == 1234
    assert filas[0]["ruta"] == "a → b", "`ejecuciones()` formatea la ruta para mostrarla"
    # `ejecucion()` la devuelve como lista, que es lo que necesita el visor.
    assert registro.ejecucion("x-11")["ruta"] == ["a", "b"]


def test_una_caida_queda_marcada_con_donde_se_corto():
    """Esto es lo que antes no existía: la ejecución que lanza dejaba CERO filas."""
    registro.abrir_ejecucion("x-12", "ana", "vendedor", "h1", "p")
    registro.marcar_error("x-12", "TimeoutError: A2A no responde", "armar_cotizacion")
    fila = next(e for e in registro.ejecuciones(50) if e["id"] == "x-12")
    assert fila["estado"] == "error"
    assert fila["desenlace"] == "error en armar_cotizacion"
    assert "TimeoutError" in fila["error"]


def test_abrir_dos_veces_el_mismo_id_no_duplica_ni_pisa():
    registro.abrir_ejecucion("x-13", "ana", "vendedor", "h1", "primera")
    registro.abrir_ejecucion("x-13", "otro", "supervisor", "h9", "segunda")
    filas = [e for e in registro.ejecuciones(50) if e["id"] == "x-13"]
    assert len(filas) == 1 and filas[0]["pregunta"] == "primera"


def test_en_curso_lista_las_que_nunca_cerraron():
    """Una ejecución colgada es invisible de otra forma, y explica un «se quedó cargando».

    El umbral en minutos importa: una ejecución recién abierta **no** está colgada, está corriendo.
    Con `minutos=-1` el corte se mueve al futuro y entra, que es la forma de probar el caso sin
    esperar diez minutos reales."""
    registro.abrir_ejecucion("x-14", "ana", "vendedor", "h1", "colgada")
    registro.abrir_ejecucion("x-15", "ana", "vendedor", "h1", "sana")
    registro.registrar_ejecucion({"id": "x-15", "desenlace": "ok", "duracion_ms": 10})
    assert [e["id"] for e in registro.en_curso(minutos=10)] == [], "recién abierta no es colgada"
    ids = [e["id"] for e in registro.en_curso(minutos=-1)]
    assert "x-14" in ids, "la que no cerró aparece"
    assert "x-15" not in ids, "la que cerró bien, no"


# --- la migración no puede tumbar el almacén ----------------------------------------------------
def test_migrar_no_lanza_aunque_la_sentencia_sea_absurda():
    """`conn()` aplica su DDL dentro del try que cae a InMem: un ALTER fallido ahí mandaría el
    almacén entero a memoria en silencio. `migrar()` existe para que eso no pase."""
    assert isinstance(almacen.migrar(["ESTO NO ES SQL"], "firma-absurda"), list)


def test_migrar_corre_una_sola_vez_por_proceso(monkeypatch):
    llamadas = []
    monkeypatch.setattr(almacen, "_MIGRADO", set())
    monkeypatch.setattr(almacen, "PG_DSN", "")        # sin PG no hay nada que migrar
    for _ in range(3):
        llamadas.append(almacen.migrar(["ALTER TABLE x ADD COLUMN y TEXT"], "firma-unica"))
    assert llamadas == [[], [], []]


# --- integración: el grafo de verdad deja su traza ----------------------------------------------
class ModeloFalso:
    """Modelo falso con guion, como en `test_catering_grafo.py`."""

    def __init__(self, guion=None, falla=False):
        self.guion, self.falla = list(guion or []), falla

    def bind_tools(self, _tools):
        def _paso(_msgs):
            if self.falla:
                raise TimeoutError("modelo caído")
            return self.guion.pop(0)
        return RunnableLambda(_paso)

    def with_structured_output(self, _schema):
        raise NotImplementedError


def _correr(guion, texto, idx):
    g = G.construir(lambda: (ModeloFalso(guion), ModeloFalso(falla=True)), InMemorySaver())
    return g.invoke({"messages": [HumanMessage(texto)], "usuario": "prueba", "rol": "vendedor",
                     "hilo": "h", "id_ejecucion": idx},
                    {"configurable": {"thread_id": "h"}})


def test_una_consulta_real_deja_la_traza_de_sus_nodos():
    """La prueba de que el cableado sirve: los nodos del grafo se anotan solos."""
    registro.abrir_ejecucion("g-1", "prueba", "vendedor", "h", "¿qué platos chinos hay?")
    _correr([AIMessage("Hay varios platos chinos sin gluten.")], "¿qué platos chinos hay?", "g-1")
    pasos = traza.pasos_de("g-1")
    nombres = [p["nombre"] for p in pasos]
    assert "guardia_entrada" in nombres and "clasificar" in nombres
    assert "registrar_ejecucion" in nombres and "guardia_salida" in nombres
    assert all(p["tipo"] == "nodo" for p in pasos)
    assert all(p["resultado"] == "ok" for p in pasos)
    assert [p["orden"] for p in pasos] == sorted(p["orden"] for p in pasos)
    # Y la fila quedó cerrada, no en curso.
    assert registro.ejecucion("g-1")["estado"] == "terminada"


def test_cada_herramienta_queda_cronometrada_por_separado():
    """Es lo que contesta «qué está lento»: antes solo existía el total de la ejecución."""
    registro.abrir_ejecucion("g-2", "prueba", "vendedor", "h", "consulta con herramienta")
    guion = [AIMessage("", tool_calls=[{"name": "listar_platos", "args": {}, "id": "1"}]),
             AIMessage("Listo.")]
    _correr(guion, "qué platos hay", "g-2")
    herr = [p for p in traza.pasos_de("g-2") if p["tipo"] == "herramienta"]
    assert [p["nombre"] for p in herr] == ["listar_platos"]
    assert herr[0]["resultado"] == "ok" and herr[0]["ms"] >= 0


def test_un_nodo_que_lanza_deja_el_error_en_la_traza(monkeypatch):
    """El caso que antes no dejaba NADA: una excepción en medio del grafo."""
    registro.abrir_ejecucion("g-3", "prueba", "vendedor", "h", "p")

    def revienta(_estado):
        raise RuntimeError("la base se cayó")
    monkeypatch.setattr(G.reglas, "clasificar_por_palabras", revienta)
    with pytest.raises(RuntimeError):
        _correr([AIMessage("x")], "cotiza algo", "g-3")
    pasos = traza.pasos_de("g-3")
    fallido = [p for p in pasos if p["resultado"] == "error"]
    assert [p["nombre"] for p in fallido] == ["clasificar"], "se sabe en qué nodo se cortó"
    assert "RuntimeError: la base se cayó" in fallido[0]["detalle"]
    # El gateway es quien cierra la fila como error; acá se comprueba que la traza basta para
    # saber el último paso, que es lo que el gateway usa para decir dónde se cortó.
    assert pasos[-1]["nombre"] == "clasificar"


def test_los_pasos_finales_no_se_pierden_por_el_contador():
    """REGRESIÓN. `registrar_ejecucion` cerraba el contador DENTRO del nodo: el orden volvía a 1,
    los dos últimos pasos chocaban con la clave primaria (id_ejecucion, orden) y se perdían **en
    silencio**, porque `registrar()` no lanza nunca. El ciclo de vida lo cierra el gateway."""
    registro.abrir_ejecucion("g-4", "prueba", "vendedor", "h", "p")
    _correr([AIMessage("Respuesta.")], "¿qué platos chinos hay?", "g-4")
    nombres = [p["nombre"] for p in traza.pasos_de("g-4")]
    assert nombres[-2:] == ["registrar_ejecucion", "guardia_salida"]
    ordenes = [p["orden"] for p in traza.pasos_de("g-4")]
    assert ordenes == list(range(1, len(ordenes) + 1)), "sin huecos ni repetidos"


def test_dos_marcas_de_tiempo_seguidas_no_empatan():
    """REGRESIÓN. `_ahora()` daba milisegundos y dos llamadas en el mismo milisegundo empataban;
    el orden lo decidía el motor y «el último error» podía ser el primero. Se rompió el empate
    con microsegundos."""
    marcas = [traza._ahora() for _ in range(50)]
    assert len(set(marcas)) == len(marcas), "ninguna marca se repite"
    assert marcas == sorted(marcas), "y son crecientes, que es lo que el ORDER BY necesita"
