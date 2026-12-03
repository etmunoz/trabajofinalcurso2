# --8<-- encabezado-grupo
# Archivo: src/agente_catering/graph.py
# Objetivo: Grafo del agente principal (router + worker): guardrail, 5 intenciones, ciclo ReAct con parada P1–P4, pedido con permisos y registro.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261130
# Última modificación: 20261203
# --8<-- fin-encabezado-grupo
"""Agente principal `agente_catering` (PROPUESTA §3). El MISMO grafo enruta y ejecuta (pauta 1,0).

  guardia_entrada ─bloqueado──────────────────────────────────────────────────┐
        │ ok                                                                  │
  clasificar (ROUTER: LLM estructurado; respaldo por palabras clave)          │
        ├─ fuera_alcance ─► respuesta_limite ─────────────────────────────────┤
        ├─ confirmar ─────► flujo_pedido (control L7/L8/L9 ANTES de escribir; │
        │                    aprobación humana con interrupt()) ──────────────┤
        ├─ consultar ─────► react_modelo ⇄ herramientas ─► responder_consulta ┤
        └─ cotizar/modificar ─► extraer_datos ─► validar_limites              │
                 ├─ no cumple / falta dato ───────────────────────────────────┤
                 └─ ok ─► react_modelo ⇄ herramientas ─► armar_cotizacion ────┤
                                                                              ▼
                                                registrar_ejecucion ─► guardia_salida ─► END

Parada del ReAct (explícita, en `react_modelo`/`herramientas`): P1 el modelo responde sin herramientas;
P2 tope `MAX_PASOS_REACT` decisiones; P3 una herramienta falla 2 veces; P4 una herramienta devuelve
FUERA_DE_LIMITE. Resiliencia: modelo principal → `MODELO_RESPALDO` → ruta determinista (la cotización
se arma igual desde las herramientas; nunca se inventa un monto ni el clima).

Vive en la capa FastAPI (decisión D1) con el checkpointer de `src/memoria/checkpointer.py`.
"""
from __future__ import annotations

import os
import re
import time
from datetime import date
from typing import Annotated, Literal, TypedDict

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field

from src.observabilidad import traza
from src.agente_catering import extraccion, grafo, prompts, registro, reglas
from src.agente_catering import herramientas as H
from src.coordinador import guardrails

MODELO = os.environ.get("MODELO", "gemini-3.5-flash-lite")
MODELO_RESPALDO = os.environ.get("MODELO_RESPALDO", "gemini-3.5-flash")
MAX_PASOS_REACT = int(os.environ.get("MAX_PASOS_REACT", "6"))
SUSTITUTOS_CALOR = ["Chapsui de verduras", "Ensalada chilena"]
_TOOLS = {t.name: t for t in H.HERRAMIENTAS_COTIZAR + H.HERRAMIENTAS_CONSULTAR}


class Intencion(BaseModel):
    """Objetivo: salida estructurada del router. Campos: intencion (una de 5), motivo (una frase)."""

    intencion: Literal["cotizar", "modificar", "consultar", "confirmar", "fuera_alcance"]
    motivo: str = Field(description="Una frase: por qué esa intención.")


class Estado(TypedDict, total=False):
    """Objetivo: estado del grafo (PROPUESTA §3.2, recortado a lo usado). `messages`, `evento` y
    `cotizacion` persisten entre turnos del hilo (memoria); el resto se reinicia en cada turno."""

    messages: Annotated[list, add_messages]
    usuario: str
    rol: str
    hilo: str
    pregunta: str
    intencion: str
    motivo: str
    evento: dict
    validacion: dict
    esperando_datos: bool
    react: list
    pasos_react: int
    fallos: dict
    parada: str
    cotizacion: dict
    respuesta: str
    ruta: list
    desenlace: str
    modelo_usado: str
    delegaciones: list
    t0: float
    id_ejecucion: str


def _texto(contenido) -> str:
    """Objetivo: texto plano de un `content` de mensaje (str o lista de partes de Gemini)."""
    if isinstance(contenido, list):
        return " ".join(p.get("text", "") if isinstance(p, dict) else str(p) for p in contenido).strip()
    return contenido or ""


def _clp(n) -> str:
    return "$" + f"{int(round(n or 0)):,}".replace(",", ".")


def _modelos_gemini():
    """Objetivo: (principal, respaldo) de Gemini, con 1 reintento interno y timeout (sin bucles)."""
    from langchain_google_genai import ChatGoogleGenerativeAI  # noqa: PLC0415

    t = float(os.environ.get("MODELO_TIMEOUT", "40"))
    return (ChatGoogleGenerativeAI(model=MODELO, max_retries=1, timeout=t),
            ChatGoogleGenerativeAI(model=MODELO_RESPALDO, max_retries=1, timeout=t))


def construir(modelos=None, checkpointer=None):
    """Objetivo: construir y compilar el grafo del agente principal.
    Entrada: modelos (callable → (principal, respaldo); por defecto Gemini, perezoso), checkpointer
    (por defecto el compartido: PostgresSaver o InMemorySaver). Salida: grafo compilado."""
    cache: dict = {}

    def llms():
        if "m" not in cache:
            cache["m"] = (modelos or _modelos_gemini)()
        return cache["m"]

    def invocar(armar, entrada):
        """Principal → respaldo (resiliencia). Salida: (respuesta, etiqueta del modelo usado).
        Errores: relanza si fallan ambos (lo maneja el nodo con la ruta determinista)."""
        principal, respaldo = llms()
        try:
            # Los dos modelos se anotan por separado: así se ve si el respaldo se está usando
            # seguido, que es el síntoma de que el principal viene fallando o sin cuota.
            with traza.externo(traza.GEMINI, MODELO):
                salida = armar(principal).invoke(entrada)
            return salida, f"{MODELO} (principal)"
        except Exception as e1:  # noqa: BLE001
            _marcar_cuota(e1)
            try:
                with traza.externo(traza.GEMINI, f"{MODELO_RESPALDO} (respaldo)"):
                    salida = armar(respaldo).invoke(entrada)
                return salida, f"{MODELO_RESPALDO} (respaldo)"
            except Exception as e2:  # noqa: BLE001
                _marcar_cuota(e2)
                raise

    # ── nodos ────────────────────────────────────────────────────────────────────────────────────
    def guardia_entrada(e: Estado) -> dict:
        texto = next((_texto(m.content) for m in reversed(e.get("messages", [])) if isinstance(m, HumanMessage)), "")
        base = {"pregunta": texto, "t0": time.time(), "react": [], "pasos_react": 0, "fallos": {}, "parada": "",
                "desenlace": "", "modelo_usado": "", "delegaciones": [], "respuesta": "", "intencion": "",
                "motivo": "", "ruta": ["guardia_entrada"]}
        v = guardrails.revisar_entrada(texto)
        if not v.ok:
            base.update(ruta=["guardia_entrada:bloqueado"], respuesta=v.mensaje, desenlace="bloqueado",
                        intencion="bloqueado", motivo="guardrail de entrada")
        return base

    def clasificar(e: Estado) -> dict:
        texto = e["pregunta"]
        kw = reglas.clasificar_por_palabras(texto)
        if reglas.fuera_explicito(texto):
            intencion, motivo, modelo = "fuera_alcance", "fuera del catálogo o del servicio (L4/L10)", ""
        elif e.get("esperando_datos") and kw not in ("confirmar", "consultar"):
            intencion, motivo, modelo = "cotizar", "completa los datos pedidos en el turno anterior", ""
        else:
            try:
                r, modelo = invocar(lambda m: m.with_structured_output(Intencion),
                                    [SystemMessage(prompts.ROUTER), HumanMessage(texto)])
                intencion, motivo = r.intencion, r.motivo
            except Exception as ex:  # noqa: BLE001 - LLM caído/cuota → respaldo por palabras clave
                intencion, motivo, modelo = kw, f"respaldo por palabras clave ({type(ex).__name__})", "palabras clave"
        if intencion == "confirmar" and extraccion.pedido_nuevo_con_ordenes(texto):
            intencion, motivo = "cotizar", "evento nuevo: confirmar/enviar exige una cotización existente"
        if intencion == "modificar" and not (e.get("cotizacion") or {}).get("id") \
                and extraccion.extraer_pedido(texto)["id_cotizacion"] is None:
            intencion, motivo = "cotizar", "no hay cotización previa que modificar (MEJORAS §D.4)"
        return {"intencion": intencion, "motivo": motivo, "modelo_usado": modelo or e.get("modelo_usado", ""),
                "ruta": e["ruta"] + [f"router:{intencion}"]}

    def respuesta_limite(e: Estado) -> dict:
        return {"respuesta": "Eso está fuera de lo que atiende Catering Sabores de Chile: cotizamos solo platos de "
                             "cocina chilena, peruana y china (p. ej. ceviche peruano o rollitos primavera chinos) y "
                             "no gestionamos pagos, tarjetas ni reservas de locales (L4/L10).",
                "desenlace": "fuera_alcance", "ruta": e["ruta"] + ["respuesta_limite"]}

    def extraer_datos(e: Estado) -> dict:
        from src.catalogo import bd_catalogo  # noqa: PLC0415

        nuevo = extraccion.extraer_evento(e["pregunta"], [r["nombre"] for r in bd_catalogo.listar_recetas()])
        previo: dict = {}
        if e["intencion"] == "modificar" or e.get("esperando_datos"):
            previo = dict(e.get("evento") or {})
            idc = nuevo.get("id_cotizacion") or (e.get("cotizacion") or {}).get("id")
            cot = registro.cotizacion(nuevo["id_cotizacion"]) if nuevo.get("id_cotizacion") else None
            if cot and registro.puede_ver(cot, e.get("usuario", ""), e.get("rol", "")):
                previo = dict(cot["datos"].get("evento", {}))
            elif nuevo.get("id_cotizacion"):
                idc = None  # ajena o inexistente: se cotiza como nueva, nunca se sobrescribe la de otro
            previo["id_cotizacion"] = idc if e["intencion"] == "modificar" else previo.get("id_cotizacion")
        for k, v in nuevo.items():
            if v not in (None, []) and k not in ("delta_personas", "id_cotizacion"):
                previo[k] = v
        if nuevo.get("delta_personas") and previo.get("personas"):
            previo["personas"] = int(previo["personas"]) + nuevo["delta_personas"]
        return {"evento": previo, "ruta": e["ruta"] + ["extraer_datos"]}

    def validar_limites(e: Estado) -> dict:
        ev = e["evento"]
        v = reglas.validar_limites(ev)
        if not v["ok"]:
            return {"validacion": v, "esperando_datos": False, "desenlace": "bloqueado",
                    "respuesta": "No puedo cotizar este evento:\n- " + "\n- ".join(v["motivos"]),
                    "ruta": e["ruta"] + ["validar_limites:no_cumple"]}
        falta = extraccion.faltantes(ev)
        if falta:
            nombres = {"fecha": "la fecha", "comuna": "la comuna", "personas": "cuántas personas",
                       "aire_libre": "si es al aire libre o bajo techo"}
            return {"validacion": v, "esperando_datos": True, "desenlace": "pedir_dato",
                    "respuesta": "Para cotizar necesito: " + ", ".join(nombres[f] for f in falta) + ".",
                    "ruta": e["ruta"] + ["pedir_dato"]}
        return {"validacion": v, "esperando_datos": False, "ruta": e["ruta"] + ["validar_limites:ok"]}

    def react_modelo(e: Estado) -> dict:
        cotizar = e["intencion"] in ("cotizar", "modificar")
        tools = H.HERRAMIENTAS_COTIZAR if cotizar else H.HERRAMIENTAS_CONSULTAR
        parada = prompts.PARADA.format(max_pasos=MAX_PASOS_REACT)
        sistema = (prompts.COTIZAR.format(hoy=date.today().isoformat(), evento=e.get("evento"),
                                          validacion=e.get("validacion"), parada=parada)
                   if cotizar else prompts.CONSULTAR.format(parada=parada))
        try:
            ai, modelo = invocar(lambda m: m.bind_tools(tools),
                                 [SystemMessage(sistema), HumanMessage(e["pregunta"])] + e.get("react", []))
        except Exception as ex:  # noqa: BLE001 - ambos modelos caídos → ruta determinista
            return {"parada": f"modelo_no_disponible ({type(ex).__name__})", "modelo_usado": "ninguno (ruta determinista)",
                    "ruta": e["ruta"] + ["react:modelo_no_disponible"]}
        pasos = e.get("pasos_react", 0) + 1
        if not getattr(ai, "tool_calls", None):
            parada = "P1"
        elif pasos >= MAX_PASOS_REACT:
            parada = "P2"
        else:
            parada = ""
        usado = e["modelo_usado"] if "respaldo" in e.get("modelo_usado", "") else modelo  # el respaldo queda a la vista
        return {"react": e.get("react", []) + [ai], "pasos_react": pasos, "parada": parada, "modelo_usado": usado,
                "ruta": e["ruta"] + [f"react:paso{pasos}" + (f":parada_{parada}" if parada else "")]}

    def herramientas(e: Estado) -> dict:
        react, fallos = list(e.get("react", [])), dict(e.get("fallos", {}))
        nuevos, ruta, deleg = [], [], list(e.get("delegaciones", []))
        for call in react[-1].tool_calls:
            nombre, t = call["name"], _TOOLS.get(call["name"])
            args = dict(call.get("args") or {})
            if nombre in H.CON_ESTADO:
                args["state"] = {"react": react + nuevos, "evento": e.get("evento", {})}
            t_h = time.perf_counter()
            try:
                salida = str(t.invoke(args)) if t else f"ERROR: herramienta desconocida «{nombre}»"
            except Exception as ex:  # noqa: BLE001 - el error vuelve al modelo como texto
                salida = f"ERROR: {type(ex).__name__}: {str(ex)[:200]}"
            ms = (time.perf_counter() - t_h) * 1000
            if salida.startswith("ERROR"):
                fallos[nombre] = fallos.get(nombre, 0) + 1
                # El error de la herramienta queda en la traza, no solo en el texto que ve el
                # modelo: `fallos` vivía en el estado y nunca se guardaba.
                traza.registrar(e.get("id_ejecucion", ""), nombre, "herramienta", ms, "error", salida[:400])
            else:
                traza.registrar(e.get("id_ejecucion", ""), nombre, "herramienta", ms)
            if nombre == "consultar_clima_evento":
                d = H.json_o_none(salida)
                if d:
                    deleg.append({k: d.get(k) for k in ("delegacion", "fuente", "encargo", "respuesta", "disponible", "fallback")})
            nuevos.append(ToolMessage(content=salida, name=nombre, tool_call_id=call["id"]))
            ruta.append(f"herramienta:{nombre}")
        parada = ""
        if any(n >= 2 for n in fallos.values()):
            parada = "P3"
        elif any(m.content.startswith(reglas.MARCA_LIMITE) for m in nuevos):
            parada = "P4"
        return {"react": react + nuevos, "fallos": fallos, "parada": parada, "delegaciones": deleg,
                "ruta": e["ruta"] + ruta + ([f"parada_{parada}"] if parada else [])}

    def armar_cotizacion(e: Estado) -> dict:
        from src.agente_catering.clima import consultar_clima  # noqa: PLC0415

        ev, val, react = e["evento"], e.get("validacion", {}), e.get("react", [])
        personas = int(ev["personas"])
        completado, deleg = [], list(e.get("delegaciones", []))
        menu = H.ultimo_resultado(react, "costear_menu")
        if not menu or not menu.get("lineas"):
            menu = H.costear(ev.get("platos") or _menu_por_defecto(ev), personas)
            completado.append("costear_menu")
        clima = None
        if ev.get("aire_libre") and val.get("con_pronostico"):
            clima = H.ultimo_resultado(react, "consultar_clima_evento")
            if clima is None:
                clima = consultar_clima(ev["comuna"], ev["fecha"])
                completado.append("consultar_clima_evento")
                deleg.append({k: clima.get(k) for k in ("delegacion", "fuente", "encargo", "respuesta", "disponible", "fallback")})
        rc = reglas.aplicar_reglas_clima(clima, ev, menu["lineas"])
        quitados = [x for x in rc["quitar"] if any(x == l["receta"] for l in menu["lineas"])]
        if quitados:  # C4: versión recomendada sin pescado crudo (si el ReAct no la costeó ya)
            restantes = [l["receta"] for l in menu["lineas"] if l["receta"] not in quitados]
            sust = [s for s in SUSTITUTOS_CALOR if s not in restantes][:len(quitados)]
            menu = H.costear(restantes + sust, personas)
            completado.append("costear_menu (sin pescado crudo, C4)")
        log = reglas.calcular_logistica(personas, bool(ev.get("aire_libre")), ev.get("horario"), rc["items"])
        total = menu["total_menu"] + sum(l["costo_clp"] for l in log if l["obligatorio"])
        quitados = quitados or (H.ultimo_resultado(react, "aplicar_reglas_clima") or {}).get("quitar", [])
        datos = {"evento": ev, "menu": menu, "clima": clima, "reglas": rc, "logistica": log, "total": total,
                 "por_persona": round(total / personas), "quitados": quitados, "recotizar_desde": val.get("recotizar_desde")}
        idc = registro.guardar_cotizacion(e.get("hilo", ""), e.get("usuario", ""), datos, total,
                                          ev.get("id_cotizacion") if e["intencion"] == "modificar" else None)
        cot = registro.cotizacion(idc)
        nota = _texto(react[-1].content) if react and isinstance(react[-1], AIMessage) and not react[-1].tool_calls else ""
        if re.search(r"\$\s?\d", nota):
            nota = ""  # L5: el LLM no escribe montos (guardia de salida de montos)
        texto = plantilla(idc, cot.get("version", 1), datos) + (f"\n\nNota del asistente: {nota}" if nota else "")
        fallback = any(d.get("fallback") or "réplica" in str(d.get("fuente", "")) for d in deleg) or \
            "respaldo" in e.get("modelo_usado", "") or e.get("parada", "").startswith("modelo")
        return {"respuesta": texto, "cotizacion": {"id": idc, "total": total, "estado": "borrador"},
                "delegaciones": deleg, "desenlace": "fallback" if fallback else "ok",
                "ruta": e["ruta"] + [f"completado:{c}" for c in completado] + ["armar_cotizacion"]}

    def responder_consulta(e: Estado) -> dict:
        react = e.get("react", [])
        ult = react[-1] if react else None
        if isinstance(ult, AIMessage) and not ult.tool_calls and _texto(ult.content):
            texto = _texto(ult.content)
            g = next((m for m in reversed(react) if isinstance(m, ToolMessage) and m.name == "buscar_grafo"), None)
            if g and (d := H.json_o_none(g.content)):
                # El aviso va ARRIBA y el recorrido abajo, y la diferencia no es estética: el
                # recorrido sustenta lo que ya se dijo, pero una advertencia de alérgenos al pie
                # llega tarde. Los dos salen de la herramienta, no del resumen del LLM.
                if aviso := grafo.aviso_restricciones(d):
                    texto = aviso + "\n\n" + texto
                if rec := grafo.recorrido_texto(d):
                    texto += "\n\n" + rec
            return {"respuesta": texto, "desenlace": "ok", "ruta": e["ruta"] + ["responder_consulta"]}
        return {"respuesta": consulta_determinista(e["pregunta"]), "desenlace": "fallback",
                "ruta": e["ruta"] + ["responder_consulta:determinista"]}

    def flujo_pedido(e: Estado) -> dict:
        from src.agente_catering import aprobacion  # noqa: PLC0415

        p = extraccion.extraer_pedido(e["pregunta"])
        idc = p["id_cotizacion"] or (e.get("cotizacion") or {}).get("id")
        ruta = e["ruta"] + ["flujo_pedido"]
        if not idc:
            return {"respuesta": "¿Qué número de cotización quieres confirmar o enviar?", "desenlace": "pedir_dato",
                    "ruta": ruta + ["pedir_dato"]}
        cot = registro.cotizacion(idc)
        if not registro.puede_ver(cot, e.get("usuario", ""), e.get("rol", "")):  # inexistente o ajena (anti-IDOR)
            return {"respuesta": f"No existe la cotización N° {idc} entre tus cotizaciones.", "desenlace": "bloqueado",
                    "ruta": ruta + ["control_permisos:ajena_o_inexistente"]}
        solo_envio = bool(p["correo"]) and not re.search(r"confirm|cierra|descuento|apru",
                                                         reglas.normalizar(e["pregunta"]))
        partes, desenlace = [], "ok"
        if not solo_envio:
            rol = e.get("rol") or "vendedor"
            decision, motivo = reglas.controlar_pedido(rol, p["descuento"], cot["total"])
            ruta.append(f"control_permisos:{decision}")
            if decision == "bloqueado":
                return {"respuesta": f"Acción bloqueada: {motivo} No se ejecutó confirmar_pedido; la cotización "
                                     f"N° {idc} sigue en estado «{cot['estado']}».",
                        "desenlace": "bloqueado", "ruta": ruta}
            neto = round(cot["total"] * (1 - p["descuento"] / 100))
            if decision == "requiere_aprobacion":
                registro.cambiar_estado(idc, "pendiente_aprobacion", motivo, p["descuento"])
                aprobacion.solicitar(idc, motivo, p["descuento"], e.get("usuario", ""))
                partes.append(f"Pedido N° {idc} pendiente de aprobación ({motivo}). Total con descuento "
                              f"{_clp(neto)}. Un supervisor debe aprobarlo en el monitor.")
                desenlace = "pendiente_aprobacion"
                ruta.append("interrupt:aprobacion_humana")
            else:
                registro.cambiar_estado(idc, "confirmado", motivo, p["descuento"])
                partes.append(f"Pedido N° {idc} confirmado con {p['descuento']:g} % de descuento (total {_clp(neto)}).")
                ruta.append("confirmar_pedido")
        if p["correo"]:
            from src.canales import correo  # noqa: PLC0415

            r = correo.enviar(p["correo"], f"Cotización N° {idc} · Catering Sabores de Chile", e["pregunta"],
                              plantilla(idc, cot.get("version", 1), cot["datos"]), ruta, "agente_catering")
            if r.get("ok"):
                partes.append(f"Cotización N° {idc} enviada a {p['correo']}.")
                ruta.append("enviar_cotizacion")
            elif "allowlist" in str(r.get("error", "")):
                partes.append(f"Acción bloqueada: {p['correo']} no está en la allowlist de destinatarios (L9).")
                ruta.append("enviar_cotizacion:bloqueado_allowlist")
                desenlace = "bloqueado" if solo_envio else desenlace
            else:
                partes.append(f"No pude enviar el correo: {r.get('error')}.")
                ruta.append("enviar_cotizacion:error")
        return {"respuesta": " ".join(partes), "desenlace": desenlace, "ruta": ruta,
                "cotizacion": {"id": idc, "total": cot["total"], "estado": desenlace}}

    def registrar_ejecucion(e: Estado) -> dict:
        # El id lo pone el gateway antes de invocar, para que la fila exista desde el principio y
        # los pasos puedan colgarse de ella. Si falta (p. ej. una invocación directa en pruebas),
        # se genera acá.
        idx = e.get("id_ejecucion") or registro.nuevo_id_ejecucion()
        react = e.get("react", [])
        tools = [m.name for m in react if isinstance(m, ToolMessage)]
        tools += [r.split(":", 1)[1] for r in e.get("ruta", []) if r.startswith("completado:")]
        reglas_clima = []
        if (cid := (e.get("cotizacion") or {}).get("id")) and e.get("intencion") in ("cotizar", "modificar") \
                and e.get("desenlace") in ("ok", "fallback"):
            reglas_clima = ((registro.cotizacion(cid) or {}).get("datos", {}).get("reglas") or {}).get("reglas", [])
        registro.registrar_ejecucion({
            "id": idx, "usuario": e.get("usuario", ""), "rol": e.get("rol", ""), "hilo": e.get("hilo", ""),
            "intencion": e.get("intencion", ""), "ruta": e.get("ruta", []), "herramientas": tools,
            "delegaciones": [f"{d.get('delegacion')}: {d.get('fuente')}" for d in e.get("delegaciones", [])],
            "reglas_clima": reglas_clima, "modelo_usado": e.get("modelo_usado", ""),
            "desenlace": (e.get("desenlace") or "ok") + (f" ({e['parada']})" if e.get("parada") else ""),
            "duracion_ms": int((time.time() - e.get("t0", time.time())) * 1000),
            "pregunta": e.get("pregunta", "")[:500], "estado": "terminada"})
        # El contador de pasos NO se cierra acá: este nodo todavía tiene que anotarse a sí mismo,
        # y después corre `guardia_salida`. Cerrarlo aquí reiniciaba el orden en 1, los dos últimos
        # pasos chocaban con la clave primaria y se perdían en silencio (lo cazó una prueba de
        # integración). Lo cierra el gateway, que es el dueño del ciclo de vida.
        return {"id_ejecucion": idx, "ruta": e["ruta"] + ["registrar_ejecucion"]}

    def guardia_salida(e: Estado) -> dict:
        texto, _ = guardrails.revisar_salida(e.get("respuesta") or "")
        final = f"{texto}\n\n🧾 id de ejecución: {e.get('id_ejecucion')}"
        return {"respuesta": final, "messages": [AIMessage(content=final)], "ruta": e["ruta"] + ["guardia_salida"]}

    # ── aristas ──────────────────────────────────────────────────────────────────────────────────
    def tras_entrada(e):
        return "bloqueado" if e.get("desenlace") == "bloqueado" else "ok"

    def tras_router(e):
        return {"cotizar": "extraer_datos", "modificar": "extraer_datos", "consultar": "react_modelo",
                "confirmar": "flujo_pedido"}.get(e["intencion"], "respuesta_limite")

    def tras_validar(e):
        return "registrar_ejecucion" if e.get("desenlace") in ("bloqueado", "pedir_dato") else "react_modelo"

    def fin_react(e):
        return "armar_cotizacion" if e["intencion"] in ("cotizar", "modificar") else "responder_consulta"

    def tras_modelo(e):
        return fin_react(e) if e.get("parada") else "herramientas"

    def tras_herramientas(e):
        return fin_react(e) if e.get("parada") else "react_modelo"

    g = StateGraph(Estado)
    # Cada nodo va envuelto: anota su paso en la traza con cuánto tardó y, si lanza, con el error
    # —y vuelve a lanzar, para no cambiar el comportamiento del grafo—. Un solo lugar, en vez de
    # instrumentar doce nodos a mano.
    for n in (guardia_entrada, clasificar, respuesta_limite, extraer_datos, validar_limites, react_modelo,
              herramientas, armar_cotizacion, responder_consulta, flujo_pedido, registrar_ejecucion, guardia_salida):
        g.add_node(n.__name__, traza.cronometrar(n))
    g.add_edge(START, "guardia_entrada")
    g.add_conditional_edges("guardia_entrada", tras_entrada, {"ok": "clasificar", "bloqueado": "registrar_ejecucion"})
    g.add_conditional_edges("clasificar", tras_router)
    g.add_edge("extraer_datos", "validar_limites")
    g.add_conditional_edges("validar_limites", tras_validar)
    g.add_conditional_edges("react_modelo", tras_modelo)
    g.add_conditional_edges("herramientas", tras_herramientas)
    for n in ("respuesta_limite", "armar_cotizacion", "responder_consulta", "flujo_pedido"):
        g.add_edge(n, "registrar_ejecucion")
    g.add_edge("registrar_ejecucion", "guardia_salida")
    g.add_edge("guardia_salida", END)
    return g.compile(checkpointer=checkpointer if checkpointer is not None else obtener_checkpointer())


def _marcar_cuota(ex: Exception) -> None:
    """Objetivo: si el error es de cuota de Gemini, dejarlo visible en el monitor (banner)."""
    try:
        from src.config import estado  # noqa: PLC0415

        if estado.es_cuota(str(ex)):
            estado.set_gemini(False, "cuota/tokens agotados")
    except Exception:  # noqa: BLE001
        pass


def _menu_por_defecto(ev: dict) -> list[str]:
    """Objetivo: menú mínimo (un fondo por cocina pedida, respetando restricciones) si el usuario no eligió
    platos y el modelo no costeó. Salida: nombres de platos del catálogo."""
    out = []
    for cocina in ev.get("cocinas") or ["chilena", "peruana", "china"]:
        validos = H.platos_validos(ev.get("restricciones") or [], cocina)
        fondo = next((p["nombre"] for p in validos if p["tipo"] == "fondo"), None) or \
            next((p["nombre"] for p in validos), None)
        if fondo:
            out.append(fondo)
    return out


def plantilla(idc: int, version: int, d: dict) -> str:
    """Objetivo: texto DETERMINISTA de la cotización (montos solo de herramientas, L5).
    Entrada: id, versión y datos guardados. Salida: str."""
    ev, menu = d["evento"], d["menu"]
    lugar = "al aire libre" if ev.get("aire_libre") else "bajo techo"
    lin = [f"COTIZACIÓN N° {idc} (v{version}) · borrador",
           f"Evento: {ev.get('fecha')} · {str(ev.get('comuna', '')).title()} · {ev.get('personas')} personas · {lugar}"
           + (f" · {'de noche' if ev['horario'] == 'noche' else 'de día'}" if ev.get("horario") else ""), "", "Menú:"]
    for l in menu["lineas"]:
        lin.append(f"  · {l['receta']} ({l['cocina']}, {l['tipo']}) — {_clp(l['costo_clp'])}")
    lin.append("  Subtotales: " + " · ".join(f"{c} {_clp(v)}" for c, v in menu["subtotal_por_cocina"].items()))
    if d.get("quitados"):
        lin.append(f"  Versión original (solo bajo techo): incluía {', '.join(d['quitados'])}.")
    lin += ["", "Logística:"]
    for l in d["logistica"]:
        marca = "" if l["obligatorio"] else " (OPCIONAL, no suma)"
        regla = f", {l['regla']}" if l["regla"] != "base" else ""
        lin.append(f"  · {l['item'].replace('_', ' ')} × {l['cantidad']} — {_clp(l['costo_clp'])}{marca}{regla}")
    clima, rc = d.get("clima"), d["reglas"]
    fuente = (clima or {}).get("fuente") or ("no aplica" if not ev.get("aire_libre") else "no disponible")
    lin += ["", f"Condición climática (fuente: {fuente}):"]
    if clima and clima.get("disponible"):
        lin.append(f"  {clima.get('condicion')}, {clima.get('min_c')}–{clima.get('max_c')} °C, "
                   f"lluvia {clima.get('precip_mm')} mm" + (f" ({clima['prob_lluvia']} %)" if clima.get("prob_lluvia") is not None else ""))
    elif clima and clima.get("motivo"):  # C7 por falla: mensaje claro, sin clima inventado ni reintento infinito
        lin.append(f"  No pude obtener el pronóstico ({clima['motivo']}; se intentó 1 vez la réplica local). "
                   f"Pide «actualiza el clima de la cotización {idc}» más tarde.")
    lin.append(f"  {rc['resumen']}")
    if d.get("recotizar_desde"):
        lin.append(f"  Recotiza el clima desde el {d['recotizar_desde']} (pronóstico de 7 días).")
    lin += ["", "Alérgenos: " + (", ".join(menu["alergenos"]) or "ninguno declarado"),
            f"TOTAL {_clp(d['total'])} · por persona {_clp(d['por_persona'])}"]
    if d["total"] > reglas.MONTO_APROBACION:
        lin.append(f"Al confirmar requerirá aprobación de un supervisor (L8: sobre {_clp(reglas.MONTO_APROBACION)}).")
    return "\n".join(lin)


def consulta_determinista(pregunta: str) -> str:
    """Objetivo: respuesta de consulta SIN LLM (ruta de respaldo): filtra el catálogo por restricciones/cocina
    o, si no hay filtros, devuelve fragmentos del RAG con su fuente. Salida: str."""
    from src.catalogo import bd_catalogo  # noqa: PLC0415

    ev = extraccion.extraer_evento(pregunta, [r["nombre"] for r in bd_catalogo.listar_recetas()])
    if ev["restricciones"] or ev["cocinas"]:
        cocina = ev["cocinas"][0] if len(ev["cocinas"]) == 1 else None
        platos = H.platos_validos(ev["restricciones"], cocina)
        filtro = ", ".join(ev["restricciones"] + ev["cocinas"])
        return (f"(Respuesta de respaldo, sin modelo) Platos que cumplen «{filtro}»: "
                + (", ".join(p["nombre"] for p in platos) or "ninguno") + ".")
    try:
        from src import rag  # noqa: PLC0415

        frags = rag.buscar(pregunta, k=2)
        return "(Respuesta de respaldo, sin modelo) Según los documentos:\n" + \
            "\n".join(f"- «{f['texto'][:300]}» (fuente: {f['fuente']})" for f in frags)
    except Exception:  # noqa: BLE001
        return "No pude responder la consulta ahora (modelo y documentos no disponibles). Intenta más tarde."


_CP = None
_GRAFO = None


def obtener_checkpointer():
    """Objetivo: checkpointer compartido del proceso (grafo principal + aprobación). Salida: checkpointer."""
    global _CP  # noqa: PLW0603
    if _CP is None:
        from src.memoria.checkpointer import crear_checkpointer  # noqa: PLC0415

        _CP, etiqueta = crear_checkpointer("agente_catering")
        print(f"[agente_catering] checkpointer: {etiqueta}")
    return _CP


def obtener_grafo():
    """Objetivo: grafo del proceso (perezoso: importar este módulo no exige GOOGLE_API_KEY). Salida: grafo."""
    global _GRAFO  # noqa: PLW0603
    if _GRAFO is None:
        _GRAFO = construir()
    return _GRAFO
