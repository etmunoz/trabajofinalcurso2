<!--encabezado-grupo-->
> **Archivo:** `evidencias/0025-coherencia-documental/EVIDENCIAS.md`  
> **Objetivo:** Evidencia del registro 0025 — coherencia documental y estado operativo explícito.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261201 · **Última modificación:** 20261201
<!--/encabezado-grupo-->

# Evidencias 0025 — Coherencia documental

| # | Archivo | Qué prueba |
|---|---|---|
| 01 | [`01-barrido.txt`](01-barrido.txt) | Que no quedan afirmaciones obsoletas en documentos vivos; las que quedan, revisadas una por una con su razón. Enlaces relativos y suite |

Evidencia de respaldo, en la carpeta de entrega porque es lo que mira el docente:

- [`../entrega/estado_operativo_20261201.txt`](../entrega/estado_operativo_20261201.txt) — qué
  subsistemas **responden** hoy, comprobado llamando al sistema con el entorno del propio servicio.
- [`../entrega/09_mcp/01-mcp-propio-en-vivo.txt`](../entrega/09_mcp/01-mcp-propio-en-vivo.txt) — el
  camino MCP operativo por el servidor propio, con la degradación de Meteosource en la traza.

## Lo medido

```
estado operativo        ->  6/6 subsistemas responden (RAG, GraphRAG, A2A, MCP, PostgreSQL, correo)
camino MCP              ->  delegacion=MCP, disponible=True, por el servidor propio
enlaces relativos       ->  175 comprobados en 20 archivos, 0 rotos
suite                   ->  310 passed, 10 skipped
encabezados §4.1        ->  63 archivos pendientes (declarado, mayoría bitácora)
```

## Qué NO se probó, y por qué

- **El canal de voz.** Se sirve y responde, pero su evidencia **no es automatizable**: necesita una
  persona hablándole al micrófono. Instrucciones en
  [`../../docs/EVIDENCIA-DE-VOZ.md`](../../docs/EVIDENCIA-DE-VOZ.md).
- **La memoria persistente no se re-verificó hoy**: exigiría **crear** una cotización y reiniciar
  servicios, es decir escribir datos reales sin necesidad. Su evidencia es del 2026-11-30
  (registro 0019), con un reinicio real de por medio.
- **Meteosource** no se probó funcionando porque **no funciona**: su clave está rechazada. Lo que
  sí se probó es que su caída **no voltea** el camino MCP.
