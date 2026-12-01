<!--encabezado-grupo-->
> **Archivo:** `respuestas/0021-mcp-servidor-openmeteo.md`  
> **Objetivo:** Resultado del registro 0021 — servidor MCP propio, qué se construyó y qué quedó pendiente.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261130 · **Última modificación:** 20261130
<!--/encabezado-grupo-->

# Salida 0021 — Servidor MCP propio sobre Open-Meteo

Prompt: [`prompts_ejecutados/0021-mcp-servidor-openmeteo.md`](../prompts_ejecutados/0021-mcp-servidor-openmeteo.md) ·
Evidencia: [`evidencias/0021-mcp-propio/`](../evidencias/0021-mcp-propio/) ·
Decisión: [`ADR-0002`](../docs/decisiones/ADR-0002-servidor-mcp-propio.md)
Rama: `feat/mcp-servidor-openmeteo` → PR (no mergeado; lo mergea el PM).

## 1. Qué se construyó

`src/integraciones/mcp_servidor_meteo.py`: servidor **MCP** con tres herramientas
(`buscar_lugar`, `pronostico_diario`, `clima_historico`) que delegan en
`src/agente_meteorologia/openmeteo.py`, ya probado. Es la **capa de protocolo**, no una
reimplementación de la red. Sirve por **stdio** y por **Streamable HTTP** (servicio `tfc2-mcp`,
`:8824`, solo `127.0.0.1`).

La cadena en `clima.py` quedó, por decisión del PM:
**MCP Meteosource → MCP propio → Open-Meteo HTTP directo.** Meteosource va primero porque es un
**proveedor distinto**: eso hace que la degradación sea real y no un rodeo sobre la misma fuente.

## 2. Verificación (lo PROBADO)

| Qué | Resultado |
|---|---|
| Suite completa | **256 passed, 10 skipped** (main: 241) |
| Tests del servidor | **15 passed**, herméticos, por `servidor.call_tool()` |
| `tools/list` por el adaptador del proyecto | las 3 herramientas con su esquema |
| Conversión a `StructuredTool` | las 3, que es como las consume el agente |
| Cadena con la clave de Meteosource rota | cae al MCP propio y **devuelve datos reales** |
| Variables nuevas en ambas plantillas | sí (DoD §13) |

Salidas literales en [`01-servidor-mcp.txt`](../evidencias/0021-mcp-propio/01-servidor-mcp.txt).

## 3. Tres cosas que aparecieron construyéndolo

**Un bug propio, cazado por su propio test.** `int(dias or 7)` trataba `0` como "no especificado"
y devolvía 7. El test parametrizado lo encontró antes de que llegara a ninguna parte.

**Un bug PREEXISTENTE en el adaptador MCP**, y es el importante: creaba su cliente `httpx` **sin
timeout**, así que httpx cortaba a los 5 s y cualquier consulta real (3-4 s más el protocolo) moría
con `"SSE stream ended without a response"`, un mensaje que no apunta a la causa. Costó tres
experimentos aislarlo —primero pareció el paso a `async`, después el transporte SSE, y fue la
versión **síncrona fallando igual** la que señaló al cliente—. Afectaba **también a Meteosource**,
así que puede explicar fallos que se atribuyeron a la clave. Ahora: `MCP_TIMEOUT_READ` (def. 45 s).

**El geocoder de Open-Meteo resuelve homónimos inesperados**: existe una *Narnia* real en
Bangladesh. No es defecto —las tools devuelven siempre el país para que quien llama lo note— y en
el sistema no llega a ocurrir porque **L3 acota el área antes** de consultar el clima. Queda fijado
con un test para que nadie lo "arregle" por sorpresa.

## 4. Nivel de estado (reglas §7)

**3/3 en el Mac**: el servidor corre, el protocolo responde y la cadena degrada, todo medido.
**0/3 en la VPS**: **no se ha desplegado**. La unit `tfc2-mcp.service` está escrita pero no
instalada, y eso necesita sudo del PM.

## 5. Pendiente

- **Desplegar**: instalar y arrancar `tfc2-mcp`, y añadir `MCP_SERVER_METEO` y `MCP_TIMEOUT_READ`
  a `/etc/tfc2.env`. Es del PM.
- **Re-correr `qa_entrega.py`** una vez desplegado: con el camino MCP vivo, la prueba E6 endurecida
  por el PR #5 (que exige Meteosource y no el respaldo) **seguirá fallando**, porque nuestro
  servidor no es Meteosource. Hay que decidir si esa prueba pasa a aceptar «MCP propio» —que es lo
  coherente con el ADR-0002— o se mantiene exigiendo el proveedor externo.
- **Riesgo de alcance**: esto añade un **sexto servicio** a días de la entrega. Conviene cerrar
  antes el PR #5.
