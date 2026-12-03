<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0041-graphrag-recorrido.md`  
> **Objetivo:** Prompt de la corrección del GraphRAG tras la estimación de nota contra la pauta.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261203 · **Última modificación:** 20261203
<!--/encabezado-grupo-->

# Prompt 0041 — Corregir el GraphRAG

**Pedido (Fabio, 2026-12-03):** «corrige los puntos 1 a 3 del GraphRAG en un PR». Vienen de la
estimación de nota hecha ese día contra la pauta y el sitio en vivo:

1. La respuesta en vivo no mostraba el **recorrido de relaciones**, que la pauta pide de forma explícita.
2. `EVIDENCIAS.md` decía que se propone «un plato por cocina». En vivo, la china queda sin plato.
3. `grafo.consultar` ignoraba los alérgenos escritos sin «sin» (`["gluten","maní"]`), y no avisaba.
