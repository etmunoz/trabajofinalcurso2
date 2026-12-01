# --8<-- encabezado-grupo
# Archivo: src/integraciones/mcp_servidor_meteo.py
# Objetivo: Servidor MCP propio sobre Open-Meteo (sin API key), para reemplazar al MCP de Meteosource.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261130
# Última modificación: 20261201
# --8<-- fin-encabezado-grupo

"""Servidor **MCP** propio que expone el clima mundial de Open-Meteo.

Por qué existe: el MCP de Meteosource depende de una **clave de terceros** que puede caducar o
revocarse —y nos pasó—, dejando la ampliación de MCP sin evidencia. Open-Meteo es **keyless**, así
que un servidor propio sobre él no tiene credencial externa que se caiga. Ver
`docs/decisiones/ADR-0002-servidor-mcp-propio.md`.

Qué expone (el mismo repertorio que daba Meteosource, para que el cliente no pierda capacidades):

    buscar_lugar(ciudad)                 -> {nombre, pais, lat, lon}      (geocodificación)
    pronostico_diario(ciudad, dias)      -> {lugar, dias:[...]}           (hasta 16 días)
    clima_historico(ciudad, fecha)       -> {lugar, observado:{...}}      (archivo)

**No emula el esquema de Meteosource a propósito.** Devuelve la forma nativa del proyecto
(`min_c`, `max_c`, `precip_mm`, `prob_lluvia`, `viento_kmh`, `condicion`), que es la que
`src/agente_catering/clima.py` necesita aguas abajo. Emular un formato ajeno sería fragilidad
gratuita; el cliente sigue soportando ambos servidores (ver `clima.py`).

El pronóstico se pide por `src/agente_meteorologia/fuentes.py`, la cadena del proyecto
(Open-Meteo y, si se cae, MET Norway); `clima_historico` sigue yendo a Open-Meteo directo, que es
quien tiene archivo. Toda la lógica de red vive en esos módulos, que ya están probados: este
módulo es la **capa de protocolo**, no una reimplementación. Si Open-Meteo no responde, cada
herramienta devuelve `{"error": …}` como texto en vez de lanzar, que es lo que la regla de
herramientas del proyecto pide (los errores se devuelven como texto).

Transportes:
    stdio            — `uv run python -m src.integraciones.mcp_servidor_meteo`
    streamable-http  — `... --http [--host H] [--port P]`  (servicio `tfc2-mcp`, :8824)
"""
from __future__ import annotations

import argparse
import os

import anyio
from mcp.server.mcpserver import MCPServer

from src.agente_meteorologia import fuentes, openmeteo

NOMBRE = "meteo-openmeteo"
INSTRUCCIONES = (
    "Clima mundial desde Open-Meteo, sin clave de API. Para una ciudad, llama primero a "
    "`buscar_lugar` y usa las coordenadas que devuelve; `pronostico_diario` acepta el nombre de "
    "la ciudad directamente. Las temperaturas van en °C, la lluvia en mm y el viento en km/h. "
    "Si un dato no está disponible, el campo viene en null: no lo inventes."
)

servidor = MCPServer(name=NOMBRE, instructions=INSTRUCCIONES, version="1.0.0")

MAX_DIAS = 16  # tope de Open-Meteo para el pronóstico diario


async def _lugar(ciudad: str) -> dict | None:
    """Objetivo: resolver una ciudad a coordenadas, sin bloquear el bucle de eventos.
    Entrada: ciudad (str). Salida: {nombre, pais, lat, lon} o None si no se resuelve."""
    return await _sin_bloquear(openmeteo.geocodificar, ciudad)


async def _sin_bloquear(fn, *args):
    """Objetivo: correr en un hilo una función de red BLOQUEANTE (`openmeteo` usa urllib), para que
    una consulta lenta no congele al servidor entero mientras atiende a otros.
    Entradas: fn (callable), *args. Salida: lo que devuelva `fn`. Errores: los propaga tal cual."""
    return await anyio.to_thread.run_sync(fn, *args)


@servidor.tool()
async def buscar_lugar(ciudad: str) -> dict:
    """Ubica una ciudad del mundo y devuelve sus coordenadas.

    Entrada: ciudad — nombre, opcionalmente con país ("Mendoza, Argentina").
    Salida: {nombre, pais, lat, lon}, o {error} si no se encuentra.
    """
    lugar = await _lugar(ciudad)
    if not lugar:
        return {"error": f"No encontré la ciudad «{ciudad}»."}
    return lugar


@servidor.tool()
async def pronostico_diario(ciudad: str, dias: int = 7) -> dict:
    """Pronóstico diario de una ciudad del mundo (hasta 16 días).

    Entrada: ciudad — nombre de la ciudad; dias — cuántos días devolver (1 a 16).
    Salida: {lugar:{nombre,pais,lat,lon}, dias:[{fecha, dia, min_c, max_c, precip_mm,
    prob_lluvia, viento_kmh, condicion}]}, o {error} si la ciudad no se resuelve o no
    responde ninguna fuente. En el camino de respaldo `prob_lluvia` viene en null:
    met.no no la publica, y el campo se deja vacío antes que inventarlo.
    """
    lugar = await _lugar(ciudad)
    if not lugar:
        return {"error": f"No encontré la ciudad «{ciudad}»."}
    # `dias or 7` sería un error: 0 es falsy y se colaría como "no especificado" (lo cazó un test).
    n = max(1, min(7 if dias is None else int(dias), MAX_DIAS))
    try:
        datos = await _sin_bloquear(fuentes.pronostico, lugar["lat"], lugar["lon"], n)
    except Exception as e:  # noqa: BLE001 - las fuentes externas pueden fallar; se informa, no se lanza
        # Si se llega aquí, `fuentes` ya probó Open-Meteo **y** el respaldo MET Norway: el error
        # no es de una fuente, es de todas. Decirlo así evita mandar a mirar el servicio equivocado.
        return {"error": f"Ninguna fuente de pronóstico respondió ({type(e).__name__})."}
    return {"lugar": lugar, "dias": datos.get("dias", [])}


@servidor.tool()
async def clima_historico(ciudad: str, fecha: str) -> dict:
    """Valores observados de una fecha pasada en una ciudad del mundo.

    Entrada: ciudad — nombre de la ciudad; fecha — día en formato AAAA-MM-DD.
    Salida: {lugar, observado:{fecha, dia, min_c, max_c, precip_mm, condicion}}, o {error}
    si la ciudad no se resuelve, la fecha no tiene dato aún o la fuente no responde.
    """
    lugar = await _lugar(ciudad)
    if not lugar:
        return {"error": f"No encontré la ciudad «{ciudad}»."}
    try:
        obs = await _sin_bloquear(openmeteo.observado, lugar["lat"], lugar["lon"], fecha)
    except Exception as e:  # noqa: BLE001
        return {"error": f"Open-Meteo no respondió ({type(e).__name__})."}
    if not obs:
        return {"error": f"Todavía no hay datos observados para {fecha}."}
    return {"lugar": lugar, "observado": obs}


def main(argv: list[str] | None = None) -> int:
    """Objetivo: arrancar el servidor por stdio (def.) o por Streamable HTTP con `--http`.
    Entradas: argv (list[str] | None). Salida: int — código de salida."""
    ap = argparse.ArgumentParser(description="Servidor MCP de clima mundial sobre Open-Meteo.")
    ap.add_argument("--http", action="store_true", help="servir por Streamable HTTP en vez de stdio")
    ap.add_argument("--host", default=os.environ.get("MCP_METEO_HOST", "127.0.0.1"))
    ap.add_argument("--port", type=int, default=int(os.environ.get("MCP_METEO_PORT", "8824")))
    a = ap.parse_args(argv)
    if a.http:
        # El gateway y los agentes viven en 127.0.0.1; este servidor también. Se publica solo
        # detrás del proxy, nunca directo (reglas §9).
        servidor.run(transport="streamable-http", host=a.host, port=a.port)
    else:
        servidor.run(transport="stdio")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
