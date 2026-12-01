<!--encabezado-grupo-->
> **Archivo:** `docs/decisiones/ADR-0002-servidor-mcp-propio.md`  
> **Objetivo:** Decisión de arquitectura — servidor MCP propio sobre Open-Meteo como respaldo del de Meteosource  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261130 · **Última modificación:** 20261130
<!--/encabezado-grupo-->

# ADR-0002 · Servidor MCP propio sobre Open-Meteo

- **Estado:** ACEPTADA (2026-11-30). Implementada en `src/integraciones/mcp_servidor_meteo.py`.
- **Decide:** el PM (Ezequiel Muñoz).

## Contexto

La ampliación de **MCP** de la pauta (PROPUESTA §7.3) se demostraba consumiendo el servidor MCP de
**Meteosource**, un tercero que exige **API key**. El 2026-11-30, durante la verificación en vivo del
PR #3, esa clave empezó a devolver:

```
search_places → Error executing tool search_places:
Meteosource does not know this API key (mistyped or revoked).
```

El sistema degradó correctamente a Open-Meteo —eso funcionó— pero la **ampliación se quedó sin
evidencia propia**, porque el camino MCP dejó de ejecutarse. Y es una dependencia que no
controlamos: puede volver a caer el día de la revisión.

Hay un segundo motivo, menos urgente pero real: hasta ahora solo demostrábamos el lado **cliente**
del protocolo.

## Decisión

**Montar un servidor MCP propio sobre Open-Meteo** (keyless) y ponerlo como **respaldo** del de
Meteosource, no como reemplazo.

El orden de la cadena importa y fue decisión explícita del PM:

| | Capa | Por qué en ese lugar |
|---|---|---|
| 1 | **MCP Meteosource** | Es un **proveedor distinto**. Eso es lo que hace que la degradación sea real y no un rodeo sobre la misma fuente. Se intenta primero, si sigue configurado. |
| 2 | **MCP propio** (Open-Meteo) | Mismo protocolo, **sin credencial de terceros**. Garantiza que el camino MCP siga vivo aunque la clave ajena muera. |
| 3 | **Open-Meteo HTTP directo** | Último recurso, ya **sin** MCP. Es la red de seguridad que ya existía. |

### Qué expone

```
buscar_lugar(ciudad)            -> {nombre, pais, lat, lon}
pronostico_diario(ciudad, dias) -> {lugar, dias:[…]}        (hasta 16 días)
clima_historico(ciudad, fecha)  -> {lugar, observado:{…}}
```

Delega en [`src/agente_meteorologia/openmeteo.py`](../../src/agente_meteorologia/openmeteo.py), que ya
estaba probado: el módulo nuevo es la **capa de protocolo**, no una reimplementación de la red.

### Lo que NO se hizo, a propósito

- **No emula el esquema de Meteosource.** Devuelve la forma nativa del proyecto, que es la que
  `clima.py` necesita aguas abajo. Emular un formato ajeno sería fragilidad gratuita.
- **No se retiró Meteosource.** Queda como primera opción si hay clave válida. El sistema demuestra
  así que habla con **cualquier** servidor MCP, que es el valor real del protocolo.
- **No lleva autenticación propia.** Escucha solo en `127.0.0.1`, igual que `langgraph dev` (`:2027`)
  y el gateway (`:8820`), y se publica únicamente detrás del proxy. Es coherente con el modelo de
  amenaza de las reglas §9; el cliente sigue enviando el Bearer, que el servidor ignora.

## Consecuencias

- ✅ La ampliación MCP **tiene evidencia reproducible** sin depender de una clave ajena.
- ✅ Se demuestran **los dos lados** del protocolo, cliente y servidor.
- ✅ Nuestro servidor entrega **`prob_lluvia` y `viento_kmh`**, que Meteosource no daba y que
  necesitan las reglas **C1, C2 y C6** — el cliente los recibía en `None`.
- ➕ **Sin dependencias nuevas**: `mcp 2.3.0` ya trae el lado servidor. Ojo: en 2.x `FastMCP` se
  renombró a **`MCPServer`** (`from mcp.server.mcpserver import MCPServer`); la documentación de
  FastMCP que circula **no aplica**.
- ➖ Un **sexto servicio** en producción (`tfc2-mcp`, `:8824`) que operar y vigilar.
- ⚠️ **Riesgo de lectura**: un evaluador podría ver "se hicieron un wrapper de su propia API" como
  evidencia más floja que integrar un MCP de terceros. Mitigación: el cliente no cambió —mismo
  adaptador, mismo transporte—, Meteosource sigue soportado, y la evidencia muestra el **handshake
  del protocolo** (`initialize`, `tools/list`, `tools/call`), que es lo que prueba que hay MCP y no
  una llamada HTTP disfrazada.

## Lo que costó encontrar (y quedó arreglado)

**El adaptador MCP creaba su cliente `httpx` sin timeout.** httpx corta a los **5 s** por defecto, y
cualquier consulta real a una fuente externa (3-4 s más el protocolo) moría con
`"SSE stream ended without a response"` — un mensaje que no apunta a la causa. Costó tres
experimentos aislarlo: primero pareció el paso a `async`, después el transporte SSE, y fue la versión
**síncrona fallando igual** la que señaló al cliente.

Era un **bug preexistente** que afectaba también a Meteosource, así que puede explicar fallos que se
atribuyeron a la clave. Ahora el timeout es configurable: `MCP_TIMEOUT_READ` (def. 45 s), alineado
con `A2A_TIMEOUT_READ`.

## Cuándo revisar esta decisión

- Si Meteosource vuelve a tener clave válida y estable: la capa 1 recupera su papel sola, sin tocar
  código.
- Si aparece otro servidor MCP de clima que aporte datos que Open-Meteo no tiene.
