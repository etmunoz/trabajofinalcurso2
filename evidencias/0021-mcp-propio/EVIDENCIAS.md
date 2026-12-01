<!--encabezado-grupo-->
> **Archivo:** `evidencias/0021-mcp-propio/EVIDENCIAS.md`  
> **Objetivo:** Evidencia del registro 0021 — salidas reales del servidor MCP propio.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261130 · **Última modificación:** 20261130
<!--/encabezado-grupo-->

# Evidencias 0021 — Servidor MCP propio

| # | Archivo | Qué prueba |
|---|---|---|
| 01 | [`01-servidor-mcp.txt`](01-servidor-mcp.txt) | Handshake del protocolo, conversión a `StructuredTool`, la cadena degradando con la clave de Meteosource rota, y la suite |

## Lo medido

```
tools/list (por el adaptador del proyecto) -> buscar_lugar · pronostico_diario · clima_historico
como StructuredTool de LangChain           -> las 3
cadena con Meteosource ROTO                -> "Open-Meteo vía MCP propio (respaldo de Meteosource)"
                                              delegacion: MCP · datos reales con prob_lluvia y viento_kmh
suite completa                             -> 256 passed, 10 skipped   (main: 241)
tests del servidor                         -> 15 passed
```

**Lo que esto demuestra para la pauta:** el camino **MCP sigue ejecutándose** aunque la clave de un
tercero esté revocada. La delegación registrada es `MCP` por protocolo, no una llamada HTTP
disfrazada — el handshake (`tools/list`) y la invocación (`tools/call`) están en la salida.

Y un detalle que no es menor: el servidor propio entrega **`prob_lluvia` y `viento_kmh`**, que
Meteosource **no** daba (el cliente los recibía en `None`) y que son justo los que necesitan las
reglas **C1, C2 y C6**.

## Qué NO se probó, y por qué

- **No se desplegó en la VPS.** La unit `tfc2-mcp.service` está escrita pero no instalada: requiere
  sudo del PM. Todo lo de arriba se midió en el Mac.
- **No se re-corrió `qa_entrega.py`.** Depende del despliegue. Y hay una decisión pendiente: la
  prueba E6 que el PR #5 endureció exige literalmente «Meteosource», así que **seguirá fallando**
  con nuestro servidor. Ver §5 del resultado.
- **Rate limiting observado:** la API gratuita de Open-Meteo devolvió `HTTPError` en varias
  llamadas seguidas durante las pruebas. El servidor lo maneja bien (informa el error, no inventa
  clima), pero conviene no encadenar consultas en la demo.
