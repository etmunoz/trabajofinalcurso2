# --8<-- encabezado-grupo
# Archivo: src/canales/vistas_traza.py
# Objetivo: Vistas de observabilidad del monitor: línea de tiempo, lentitud, salud externa y auditoría.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261202
# Última modificación: 20261202
# --8<-- fin-encabezado-grupo

"""Las vistas que **muestran** lo que la traza guarda (fase 4 de la observabilidad).

Viven aparte de `monitor.py` para que ese archivo siga siendo el panel de operación: estas cuatro
vistas son otra cosa —investigar una ejecución, buscar lentitud, mirar la salud de los terceros,
auditar quién cambió qué— y juntas doblaban su tamaño.

Cada función devuelve **HTML sin la envoltura** de la página: el monitor las enmarca con su propio
encabezado, su estilo y su sesión. Así no hay dos plantillas que mantener.

Ninguna consulta puede tumbar el monitor: las funciones de `traza` devuelven listas vacías si la
base no responde, y acá eso se muestra como "sin registros".
"""
from __future__ import annotations

import html as _html

from src.agente_catering import registro
from src.observabilidad import traza

ESTILO = """<style>
 .barra{background:#e8eaf0;border-radius:4px;height:14px;position:relative;min-width:60px}
 .barra i{display:block;height:100%;border-radius:4px;background:#0b5}
 .barra i.err{background:#c0392b}
 .barra span{position:absolute;right:4px;top:-1px;font-size:11px;color:#444}
 .pill{display:inline-block;padding:1px 8px;border-radius:10px;font-size:12px}
 .pill.ok{background:#dff3e6;color:#0a6} .pill.err{background:#fdecea;color:#c0392b}
 .pill.curso{background:#fff8e1;color:#8a6d00}
 .sub{color:#888;font-size:12px}
 .filtros{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0;font-size:13px}
 .filtros a{padding:4px 10px;border:1px solid #e3e3e3;border-radius:14px;background:#fff;text-decoration:none}
 .filtros a.sel{background:#0b5;color:#fff;border-color:#0b5}
</style>"""


def _seguro(fn, por_defecto):
    """Objetivo: consultar sin que un problema de base tumbe la vista.

    Las funciones de `traza` ya devuelven listas vacías si la base no responde, pero las de
    `registro` **propagan** —y eso es correcto para quien necesita saber que falló—. Acá no: si el
    visor de observabilidad se cae cuando la base tiene un problema, se cae exactamente cuando uno
    quería mirarlo.

    Entradas: fn (callable sin argumentos), por_defecto (lo que se devuelve si falla).
    Salida: el resultado de `fn`, o `por_defecto`."""
    try:
        return fn()
    except Exception:  # noqa: BLE001 - una vista degradada es mejor que un 500
        return por_defecto


def _pill(resultado: str) -> str:
    """Objetivo: etiqueta de color para un resultado. Entradas: resultado (str). Salida: HTML."""
    clase = {"ok": "ok", "terminada": "ok", "error": "err", "en_curso": "curso"}.get(resultado, "")
    return f'<span class="pill {clase}">{_html.escape(resultado or "-")}</span>'


def _barra(ms: int, tope: int, error: bool = False) -> str:
    """Objetivo: barra proporcional para comparar duraciones de un vistazo — el número solo no
    deja ver que un paso se llevó el 90 % del tiempo.
    Entradas: ms (int), tope (int) el máximo con el que se compara, error (bool). Salida: HTML."""
    ancho = min(100, round(100 * ms / tope)) if tope > 0 else 0
    return (f'<div class=barra><i class="{"err" if error else ""}" style="width:{ancho}%"></i>'
            f'<span>{ms} ms</span></div>')


# --- una ejecución, paso a paso -----------------------------------------------------------------
def ejecucion(id_ejecucion: str) -> str:
    """Objetivo: la línea de tiempo de una ejecución: qué corrió, cuánto tardó cada paso y qué
    terceros se llamaron. Es la vista que contesta «por qué pasó esto».
    Entradas: id_ejecucion (str). Salida: str — el HTML."""
    fila = _seguro(lambda: registro.ejecucion(id_ejecucion), None)
    if not fila:
        return (f"<p>No hay ninguna ejecución con id <code>{_html.escape(id_ejecucion)}</code>.</p>"
                '<p><a href="ejecuciones">Ver las últimas ejecuciones</a></p>')
    pasos = traza.pasos_de(id_ejecucion)
    externas = [x for x in traza.llamadas_externas(200) if x["id_ejecucion"] == id_ejecucion]
    tope = max([p["ms"] for p in pasos] or [1])

    cab = (f"<h2>Ejecución <code>{_html.escape(id_ejecucion)}</code></h2>"
           f"<div class=cards>"
           f"<div class=card>Estado<b>{_pill(fila.get('estado') or '')}</b></div>"
           f"<div class=card>Desenlace<b style='font-size:15px'>{_html.escape(str(fila.get('desenlace') or '-'))}</b></div>"
           f"<div class=card>Duración<b>{fila.get('duracion_ms') or '-'}<span class=sub> ms</span></b></div>"
           f"<div class=card>Intención<b style='font-size:15px'>{_html.escape(str(fila.get('intencion') or '-'))}</b></div>"
           f"<div class=card>Usuario<b style='font-size:15px'>{_html.escape(str(fila.get('usuario') or '-'))}</b></div>"
           f"</div>"
           f"<p class=sub>Pregunta: {_html.escape(str(fila.get('pregunta') or ''))}</p>")
    if fila.get("error"):
        cab += f'<div class=nota><b>Error:</b> {_html.escape(str(fila["error"]))}</div>'

    if not pasos:
        cuerpo = ("<p class=sub>Sin traza paso a paso. Pasa con las ejecuciones anteriores al "
                  "2026-12-02, o si se podó el detalle.</p>")
    else:
        trs = ""
        for p in pasos:
            err = p["resultado"] == "error"
            trs += (f"<tr><td>{p['orden']}</td>"
                    f"<td><b>{_html.escape(p['nombre'])}</b> <span class=sub>{_html.escape(p['tipo'])}</span></td>"
                    f"<td style='width:45%'>{_barra(p['ms'], tope, err)}</td>"
                    f"<td>{_pill(p['resultado'])}</td>"
                    f"<td class=sub>{_html.escape((p['detalle'] or '')[:160])}</td></tr>")
        cuerpo = ("<h2>Línea de tiempo</h2>"
                  "<table><tr><th>#</th><th>Paso</th><th>Duración</th><th></th><th>Detalle</th></tr>"
                  f"{trs}</table>")

    if externas:
        tope_e = max(x["ms"] for x in externas)
        tre = "".join(
            f"<tr><td><b>{_html.escape(x['servicio'])}</b></td><td>{_html.escape(x['operacion'])}</td>"
            f"<td style='width:35%'>{_barra(x['ms'], tope_e, x['resultado'] == 'error')}</td>"
            f"<td>{_pill(x['resultado'])}</td><td>{_html.escape(x['codigo'] or '')}</td>"
            f"<td class=sub>{_html.escape((x['detalle'] or '')[:120])}</td></tr>" for x in externas)
        cuerpo += ("<h2>Llamadas a terceros de esta ejecución</h2>"
                   "<table><tr><th>Servicio</th><th>Operación</th><th>Duración</th><th></th>"
                   f"<th>Código</th><th>Detalle</th></tr>{tre}</table>")

    extra = ""
    for etiqueta, clave in (("Ruta", "ruta"), ("Herramientas", "herramientas"),
                            ("Delegaciones", "delegaciones"), ("Reglas de clima", "reglas_clima")):
        v = fila.get(clave)
        if v:
            texto = " → ".join(map(str, v)) if clave == "ruta" and isinstance(v, list) else (
                ", ".join(map(str, v)) if isinstance(v, list) else str(v))
            extra += f"<tr><td>{etiqueta}</td><td>{_html.escape(texto)}</td></tr>"
    if extra:
        cuerpo += f"<h2>Lo que registró el agente</h2><table>{extra}</table>"
    return cab + cuerpo + '<p><a href="ejecuciones">&larr; Volver a las ejecuciones</a></p>'


# --- lista de ejecuciones ------------------------------------------------------------------------
_FILTROS = (("", "todas"), ("error", "con error"), ("en_curso", "en curso"), ("terminada", "terminadas"))


def ejecuciones(filtro: str = "") -> str:
    """Objetivo: las últimas ejecuciones, filtrables por estado, cada una enlazada a su detalle.
    Entradas: filtro (str) '' | 'error' | 'en_curso' | 'terminada'. Salida: str — el HTML."""
    todas = _seguro(lambda: registro.ejecuciones(120), [])
    filas = [f for f in todas if not filtro or (f.get("estado") or "terminada") == filtro]
    chips = "".join(
        f'<a class="{"sel" if filtro == v else ""}" href="ejecuciones?estado={v}">{t}</a>'
        for v, t in _FILTROS)

    colgadas = _seguro(lambda: registro.en_curso(minutos=10), [])
    aviso = ""
    if colgadas:
        aviso = (f'<div class=nota><b>{len(colgadas)} ejecución(es) llevan más de 10 minutos '
                 f'«en curso»</b>: se quedaron pegadas, o el proceso murió en medio. '
                 f'Son invisibles de otra forma.</div>')

    trs = ""
    for f in filas[:60]:
        idx = f.get("id") or ""
        trs += (f"<tr><td class=sub>{_html.escape(str(f.get('ts') or '')[:19])}</td>"
                f"<td><a href='ejecucion?id={_html.escape(idx)}'><code>{_html.escape(idx[-12:])}</code></a></td>"
                f"<td>{_html.escape(str(f.get('usuario') or ''))}</td>"
                f"<td>{_html.escape(str(f.get('intencion') or ''))}</td>"
                f"<td>{_pill(f.get('estado') or 'terminada')}</td>"
                f"<td>{_html.escape(str(f.get('desenlace') or ''))}</td>"
                f"<td>{f.get('duracion_ms') or ''}</td></tr>")
    tabla = (f"<table><tr><th>Fecha</th><th>Id</th><th>Usuario</th><th>Intención</th><th>Estado</th>"
             f"<th>Desenlace</th><th>ms</th></tr>{trs}</table>" if trs else
             "<table><tr><td class=vacio>&mdash; sin ejecuciones (o el registro no responde) "
             "&mdash;</td></tr></table>")
    return (f"<h2>Ejecuciones</h2>{aviso}<div class=filtros>{chips}</div>"
            f"<p class=sub>Haz clic en un id para ver su línea de tiempo paso a paso.</p>{tabla}")


# --- lentitud -------------------------------------------------------------------------------------
def lentitud() -> str:
    """Objetivo: dónde se va el tiempo, por paso, con p50/p95. Contesta «qué está lento» con
    números en vez de impresiones. Salida: str — el HTML."""
    filas = traza.lentitud(3000)
    if not filas:
        return ("<h2>Lentitud</h2><p class=sub>Todavía no hay pasos registrados. Aparecen solos "
                "con el uso del sistema.</p>")
    tope = max(f["p95"] for f in filas) or 1
    trs = "".join(
        f"<tr><td><b>{_html.escape(f['nombre'])}</b></td><td class=sub>{_html.escape(f['tipo'])}</td>"
        f"<td>{f['veces']}</td><td>{f['p50']}</td>"
        f"<td style='width:35%'>{_barra(f['p95'], tope, f['errores'] > 0)}</td>"
        f"<td>{f['max']}</td>"
        f"<td>{('<span class=\"pill err\">' + str(f['errores']) + '</span>') if f['errores'] else '0'}</td></tr>"
        for f in filas)
    return ("<h2>Lentitud por paso</h2>"
            "<p class=sub>Últimos 3000 pasos. El <b>p95</b> es la cifra que importa: el promedio "
            "esconde la llamada de 9 segundos entre nueve de 400 ms.</p>"
            "<table><tr><th>Paso</th><th>Tipo</th><th>Veces</th><th>p50 ms</th><th>p95 ms</th>"
            f"<th>máx</th><th>Errores</th></tr>{trs}</table>")


# --- salud de los terceros ------------------------------------------------------------------------
def externos(servicio: str = "") -> str:
    """Objetivo: cómo se portan los servicios que no controlamos. Contesta «qué servicio externo no
    funciona», con historia. Entradas: servicio (str) filtro opcional. Salida: str — el HTML."""
    salud = traza.salud_externa(24)
    if not salud:
        return ("<h2>Servicios externos</h2><p class=sub>Sin llamadas registradas en las últimas "
                "24 horas.</p>")
    tope = max(s["p95"] for s in salud) or 1
    trs = "".join(
        f"<tr><td><a href='externos?servicio={_html.escape(s['servicio'])}'><b>{_html.escape(s['servicio'])}</b></a></td>"
        f"<td>{s['llamadas']}</td>"
        f"<td>{('<span class=\"pill err\">' + str(s['errores']) + '</span>') if s['errores'] else '0'}</td>"
        f"<td>{s['pct_error']} %</td><td>{s['p50']}</td>"
        f"<td style='width:28%'>{_barra(s['p95'], tope, s['errores'] > 0)}</td>"
        f"<td class=sub>{_html.escape(s['ultimo_error'][:90] or '—')}</td>"
        f"<td class=sub>{_html.escape(s['ultimo_ok'] or '—')}</td></tr>" for s in salud)
    cuerpo = ("<h2>Servicios externos (últimas 24 h)</h2>"
              "<p class=sub>Lo que el sistema no controla: el modelo, las dos fuentes de clima, el "
              "A2A, los dos MCP, el correo y el Redis del RAG.</p>"
              "<table><tr><th>Servicio</th><th>Llamadas</th><th>Errores</th><th>% error</th>"
              f"<th>p50 ms</th><th>p95 ms</th><th>Último error</th><th>Último OK</th></tr>{trs}</table>")
    if servicio:
        det = traza.llamadas_externas(60, servicio)
        tr2 = "".join(
            f"<tr><td class=sub>{_html.escape(x['ts'][:19])}</td><td>{_html.escape(x['operacion'])}</td>"
            f"<td>{x['ms']}</td><td>{_pill(x['resultado'])}</td><td>{_html.escape(x['codigo'] or '')}</td>"
            f"<td class=sub>{_html.escape((x['detalle'] or '')[:110])}</td>"
            f"<td>{('<a href=\"ejecucion?id=' + _html.escape(x['id_ejecucion']) + '\">ver</a>') if x['id_ejecucion'] else ''}</td>"
            f"</tr>" for x in det)
        cuerpo += (f"<h2>Últimas llamadas a {_html.escape(servicio)}</h2>"
                   "<table><tr><th>Fecha</th><th>Operación</th><th>ms</th><th></th><th>Código</th>"
                   f"<th>Detalle</th><th>Ejecución</th></tr>{tr2}</table>")
    return cuerpo


# --- auditoría ------------------------------------------------------------------------------------
def auditoria() -> str:
    """Objetivo: quién cambió qué, en el monitor y en la administración. Hasta ahora esas dos apps
    hacían CRUD sin dejar rastro de quién. Salida: str — el HTML."""
    filas = traza.auditoria(80)
    if not filas:
        return ("<h2>Auditoría</h2><p class=sub>Sin cambios registrados todavía. Aparecen solos "
                "cuando alguien acciona algo en el monitor o en la administración.</p>")
    trs = "".join(
        f"<tr><td class=sub>{_html.escape(a['ts'][:19])}</td>"
        f"<td><b>{_html.escape(a['usuario'] or '')}</b></td>"
        f"<td class=sub>{_html.escape(a['sitio'] or '')}</td>"
        f"<td><code>{_html.escape(a['accion'] or '')}</code></td>"
        f"<td>{_html.escape(a['objeto'] or '')}</td>"
        f"<td>{_pill(a['resultado'] or 'ok')}</td>"
        f"<td class=sub>{_html.escape((a['detalle'] or '')[:120])}</td></tr>" for a in filas)
    return ("<h2>Auditoría de cambios</h2>"
            "<p class=sub>Toda acción que modifica datos, con quién la hizo. Los intentos "
            "<b>rechazados</b> también quedan: un revisor empujando la puerta es información. "
            "Las claves y los secretos nunca se guardan, solo que se cambiaron.</p>"
            "<table><tr><th>Fecha</th><th>Quién</th><th>Sitio</th><th>Acción</th><th>Objeto</th>"
            f"<th></th><th>Detalle</th></tr>{trs}</table>")


# --- resumen para el panel -----------------------------------------------------------------------
def resumen() -> str:
    """Objetivo: el bloque de tarjetas que va arriba del panel, con los enlaces a las vistas.
    Salida: str — el HTML."""
    ejec = _seguro(lambda: registro.ejecuciones(200), [])
    con_error = sum(1 for e in ejec if (e.get("estado") or "") == "error")
    colgadas = len(_seguro(lambda: registro.en_curso(minutos=10), []))
    salud = traza.salud_externa(24)
    caidos = [s["servicio"] for s in salud if s["pct_error"] >= 50]
    peor = max((f["p95"] for f in traza.lentitud(1000)), default=0)
    aviso = (f'<div class=nota><b>Servicios con más de la mitad de las llamadas fallando:</b> '
             f'{_html.escape(", ".join(caidos))}. <a href="externos">Ver detalle</a></div>'
             if caidos else "")
    return (f"{aviso}<div class=cards>"
            f"<div class=card>Ejecuciones<b>{len(ejec)}</b></div>"
            f"<div class=card>Con error<b class={'no' if con_error else 'ok'}>{con_error}</b></div>"
            f"<div class=card>Colgadas<b class={'no' if colgadas else 'ok'}>{colgadas}</b></div>"
            f"<div class=card>Paso más lento<b>{peor}<span class=sub> ms p95</span></b></div>"
            f"</div>"
            '<p class=filtros><a href="ejecuciones">Ejecuciones y trazas</a>'
            '<a href="lentitud">Lentitud</a><a href="externos">Servicios externos</a>'
            '<a href="auditoria">Auditoría</a></p>')
