<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0024-respaldo-metno.md`  
> **Objetivo:** Prompt del registro 0024 — segunda fuente de pronóstico como respaldo.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261201 · **Última modificación:** 20261201
<!--/encabezado-grupo-->

# Prompt 0024 — Respaldo del pronóstico

## Pedido del PM

> «qué hay similar a open-meteo que podamos usar como fallback» → tras comparar candidatos:
> «tenemos que abordarlo hoy».

## Cómo se eligió

Se probaron los candidatos **contra las coordenadas reales** del caso (Mendoza y Pirque), no de
memoria:

| | Sin clave | `prob_lluvia` | Horizonte | Fiabilidad |
|---|---|---|---|---|
| Open-Meteo (actual) | ✅ | ✅ | 16 días | se sobrecarga |
| **MET Norway** | ✅ (exige User-Agent) | ❌ | ~10 días | instituto público |
| wttr.in | ✅ | ✅ | **3 días** | servicio comunitario |

Criterio decisivo: **sin credencial que caduque**, la misma lección del ADR-0002. wttr.in quedó
fuera por horizonte (3 días contra los 7 que razona L2) y por fragilidad.

Decisión en [`ADR-0003`](../docs/decisiones/ADR-0003-respaldo-de-pronostico.md).
