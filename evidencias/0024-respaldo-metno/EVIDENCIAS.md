<!--encabezado-grupo-->
> **Archivo:** `evidencias/0024-respaldo-metno/EVIDENCIAS.md`  
> **Objetivo:** Evidencia del registro 0024 — la cadena de fuentes del pronóstico.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261201 · **Última modificación:** 20261201
<!--/encabezado-grupo-->

# Evidencias 0024 — Respaldo del pronóstico

| # | Archivo | Qué prueba |
|---|---|---|
| 01 | [`01-cadena-de-fuentes.txt`](01-cadena-de-fuentes.txt) | Los dos caminos observados en producción, met.no contra la API real en dos ciudades, y el bug del solapamiento con su corrección |
| 02 | [`02-puesta-en-servicio.txt`](02-puesta-en-servicio.txt) | Que el respaldo quedó **corriendo**: merge, md5 de la VPS contra `main`, servicios activos, `METNO_USER_AGENT` en los procesos y el servidor MCP respondiendo por el protocolo |

## Lo medido

```
Open-Meteo caído (503)      ->  fuentes eligió met.no, con datos correctos
Open-Meteo recuperado (200) ->  fuentes eligió open-meteo
suite                       ->  309 passed, 10 skipped   (antes: 285)
```

**La caída no se simuló**: ocurrió de verdad y se observó el cambio de fuente en **los dos
sentidos**, sin intervención.

## Qué NO se probó, y por qué

- **No está en servicio**: los procesos no se han reiniciado, así que siguen con la fuente única.
- **`tools/qa_mcp.py` se dejó fuera de la cadena a propósito**: usa Open-Meteo como control para
  detectar clima inventado y debe seguir contrastando contra la fuente directa.
