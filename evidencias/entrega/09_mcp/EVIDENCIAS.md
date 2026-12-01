<!--encabezado-grupo-->
> **Archivo:** `evidencias/entrega/09_mcp/EVIDENCIAS.md`  
> **Objetivo:** MCP · clima mundial — índice a la evidencia registrada.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261201 · **Última modificación:** 20261201
<!--/encabezado-grupo-->

# Mcp — MCP · clima mundial

✅ **Operativo, con evidencia propia** desde el 2026-12-01. Mendoza se resuelve por el **camino
MCP** (`delegacion: MCP`) y lo entrega el **servidor MCP propio** (ADR-0002), con datos reales.

La traza muestra la degradación **ocurriendo**: el MCP de Meteosource responde *"does not know this
API key (mistyped or revoked)"* y el servidor propio toma el relevo **sin que el agente cambie de
protocolo**. **La clave de Meteosource sigue rechazada** y no se arregló: es exactamente el
escenario que motivó tener un MCP propio, y verlo fallar y ser cubierto demuestra más que un
camino feliz.

## Dónde está la evidencia

- [**El camino MCP en producción**, con el entorno del servicio](01-mcp-propio-en-vivo.txt)
- [Servidor propio: handshake y despliegue](../../0022-mcp-propio/01-servidor-mcp.txt)
- [Decisión de arquitectura](../../../docs/decisiones/ADR-0002-servidor-mcp-propio.md)
- [Diagnóstico de la clave rechazada](../../0019-pr-3/03-ampliaciones-en-vivo.txt)

> Las salidas literales viven en la bitácora, no duplicadas aquí: esta carpeta es el índice que
> pide la propuesta §11. La tabla por criterio, con lo esperado y lo obtenido, está en
> [`../EVIDENCIAS.md`](../EVIDENCIAS.md).
