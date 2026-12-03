<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0042-alergenos-cotizar-y-secretos.md`  
> **Objetivo:** Prompt de la revisión del reporte de Fabio y del PR con lo que sus PR no cubren.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261203 · **Última modificación:** 20261203
<!--/encabezado-grupo-->

# Prompt 0042 — Que los PR de Fabio cubran todo, y lo que falte armarlo

**Pedido del PM (2026-12-03):** *"arregla todo lo que dijo, quizás dejó algo en alguna parte y no
hizo realmente un PR"*, y después: *"ve que cubran todo lo que nos dijo, lo que falte lo armas tú
como PR"*.

Fabio Durán había mandado cinco hallazgos ordenados por gravedad, avisando que venía un PR.

## Lo primero fue comprobar la premisa

**Sí hizo PR, y dos**: el #25 (ruteo a `modificar`) y el #26 (recorrido del grafo y alérgenos). La
sospecha de que no los hubiera abierto era infundada, y confirmarlo antes de escribir nada evitó
duplicar su trabajo.

## Lo segundo fue no creerle a nadie sin verificar

Cada uno de los cinco hallazgos se reprodujo antes de aceptarlo. De ahí salieron tres cosas que el
reporte no decía:

- **El fallo del filtro de alérgenos es más amplio**: también está en `platos_validos()`, el camino
  de las **cotizaciones**, que su PR no toca.
- **Un matiz en su punto 2**: los 10 platos chinos se descartan por dos razones (5 por gluten, 5 por
  el almacén asiático), no solo por el almacén. La conclusión es correcta; el motivo, parcial.
- **La causa de que la clave de Redis pasara desapercibida**: el escaneo de secretos excluye `*.md`
  y `tests/`, que es justo donde estaba.

## Y una discrepancia de criterio, dicha

Fabio ordenó los hallazgos de más a menos grave y puso el del filtro **tercero**. Va primero: los
otros cuestan puntos, ese devuelve comida con un alérgeno que el cliente pidió excluir.

El resultado está en [`respuestas/0042-alergenos-cotizar-y-secretos.md`](../respuestas/0042-alergenos-cotizar-y-secretos.md).
