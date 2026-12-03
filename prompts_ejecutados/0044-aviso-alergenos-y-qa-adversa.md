<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0044-aviso-alergenos-y-qa-adversa.md`  
> **Objetivo:** Prompt de la revisión de la segunda validación de Fabio sobre lo desplegado.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261203 · **Última modificación:** 20261203
<!--/encabezado-grupo-->

# Prompt 0044 — Revisar la validación de Fabio sobre lo desplegado

**Pedido del PM (2026-12-03):** *"Revisa todo esto. Me lo envió Fabio."*

Fabio había vuelto a probar el sitio tras el despliegue y mandó cuatro puntos: ruteo 3/3, GraphRAG
3/3 con un «problema menor», un pedido ajeno confirmado por accidente, y la QA en 13/14 por la
cuenta usada.

## Lo que había que decidir

**Si el «problema menor» era menor.** No lo era: el texto del modelo listaba un plato con leche
como apto mientras el aviso, al pie, decía que la lactosa no se había filtrado. Es el mismo fallar
abierto de la mañana, una capa más arriba.

**Qué hacer con el pedido confirmado.** Primero averiguar de quién era y en qué estado estaba
antes, porque la evidencia de la entrega afirma algo sobre esa misma cotización.

El resultado está en
[`respuestas/0044-aviso-alergenos-y-qa-adversa.md`](../respuestas/0044-aviso-alergenos-y-qa-adversa.md).
