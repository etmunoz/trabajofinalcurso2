<!--encabezado-grupo-->
> **Archivo:** `evidencias/0020-qa-adversa/EVIDENCIAS.md`  
> **Objetivo:** Registro 0020 — evidencias: JSON de la QA en vivo y de la batería adversa (antes de las correcciones).  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261130 · **Última modificación:** 20261130
<!--/encabezado-grupo-->

# Registro 0020 · Evidencias

| Archivo | Qué | Entorno / fecha | Resultado |
|---|---|---|---|
| `qa_vivo_20261130_1947.json` | `tools/qa_entrega.py` (criterios de la pauta) | sabores.etmk.cl · 2026-11-30 19:47 | 14/14 con el criterio de esa corrida; **13/14 con el criterio actual**, porque el caso `mcp` pasaba por el respaldo y el propio PR endureció esa prueba después de correrla (ver §MCP) |
| `qa_adversa_20261130_1951.json` | `tools/qa_adversa.py` (23 casos adversos) | sabores.etmk.cl · 2026-11-30 19:51 | 18 correctos, 5 débiles (C3, C4, F3, F4, I3 → corregidos en 0020) |
| `qa_mcp_20261130_2051.json` | `tools/qa_mcp.py` (9 casos ruta Mendoza/MCP + contraste con Open-Meteo directo) | sabores.etmk.cl · 2026-11-30 20:51 | 7 ✅, M8 ❌ (corregido), M6 ⚠️; MCP Meteosource caído en todas → respaldo |

Las credenciales no aparecen en los JSON (verificado con `grep -cF`: 0).
Efectos en producción de las corridas: cotización N° 9 (F2) y pedido N° 7 pendiente de aprobación (E9b) del usuario de QA.
