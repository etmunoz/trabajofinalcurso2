<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0022-mcp-servidor-openmeteo.md`  
> **Objetivo:** Prompt del registro 0022 — servidor MCP propio sobre Open-Meteo.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261130 · **Última modificación:** 20261130
<!--/encabezado-grupo-->

# Prompt 0022 — Servidor MCP propio sobre Open-Meteo

## Pedido del PM

> «quiero que propongas en la creación de un servidor MCP sobre OpenMeteo, para reemplazar el MCP
> que estamos usando, dame un plan para ello.» → tras el plan: «si, genera el server mcp. Dame el
> plan detallado.»

Y, a mitad de la construcción, una corrección de diseño:

> «al mcp server que estas montando sobre open meteo, lo dejas como fallback del OpenMeteo para el
> caso del mensaje que me dijiste.»

## Motivo

La clave de Meteosource empezó a devolver *"does not know this API key (mistyped or revoked)"*
durante la verificación en vivo del PR #3. El sistema degradó bien, pero la **ampliación de MCP se
quedó sin evidencia propia**, y es una dependencia que no controlamos: puede volver a caer el día de
la revisión.

## Decisión de alcance tomada con el PM

El servidor propio **no reemplaza** a Meteosource: queda como **respaldo**. El orden de la cadena lo
fijó el PM y es mejor que la propuesta inicial, porque mantener a Meteosource delante conserva un
**proveedor distinto** en la cadena —que es lo que hace real la degradación— mientras el servidor
propio garantiza que el camino MCP no muera con una clave ajena.

Registrado en [`docs/decisiones/ADR-0002`](../docs/decisiones/ADR-0002-servidor-mcp-propio.md).
