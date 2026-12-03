<!--encabezado-grupo-->
> **Archivo:** `respuestas/0041-graphrag-recorrido.md`  
> **Objetivo:** Respuesta 0041: qué se cambió en el GraphRAG y por qué.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261203 · **Última modificación:** 20261203
<!--/encabezado-grupo-->

# Respuesta 0041 — GraphRAG: recorrido en la respuesta y alérgenos sin prefijo

1. **Alérgenos** (`src/agente_catering/grafo.py`): las restricciones valen con o sin «sin», «libre de»
   o «no». Lo que el grafo no reconoce (p. ej. «lactosa») vuelve en `no_reconocidas` y se avisa en la
   respuesta. Antes se ignoraba sin aviso: con `["gluten","maní"]` proponía *Pollo con maní*.
2. **Recorrido** (`grafo.recorrido_texto` + `responder_consulta` en `graph.py`): si el ReAct usó
   `buscar_grafo`, la respuesta termina con el bloque «Recorrido en el grafo»: el plato elegido por
   cocina y cada descarte con su camino. Sale de la salida de la herramienta, así que no depende de que
   el LLM lo cite.
3. **Documentación:** `evidencias/entrega/EVIDENCIAS.md`, `07_graphrag/EVIDENCIAS.md` y
   `docs/GUION-DEMO.md` dicen ahora lo que el sistema hace. Con la pregunta de la demo la cocina china
   queda sin plato: es el resultado correcto, porque sus 10 platos usan gluten o el almacén asiático.

**Revisión DoD §13:** no toca zona sensible; sin variables de entorno ni dependencias nuevas;
encabezados al día; 5 casos de prueba nuevos (3 funciones, una parametrizada); suite y eval en verde
(ver evidencia). **No verificado en vivo:** hay que repetir la pregunta de la demo después del deploy.
