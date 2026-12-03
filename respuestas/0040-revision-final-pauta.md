<!--encabezado-grupo-->
> **Archivo:** `respuestas/0040-revision-final-pauta.md`  
> **Objetivo:** Resultado de las dos revisiones contra la pauta y del barrido documental que siguió.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261203 · **Última modificación:** 20261203
<!--/encabezado-grupo-->

# Respuesta 0040 — Lo que encontraron dos lecturas de la misma pauta

## Resumen

**La base (3,0) y las seis ampliaciones declaradas (+3,0) están demostradas.** Las dos revisiones
encontraron **siete huecos**, seis ya cerrados y uno abierto. **Ninguno de los siete estaba en el
código.**

## Lo que quedó demostrado

| Criterio | Verificado | Dónde se ve mejor |
|---|---|---|
| Router + ReAct con parada explícita | 5 intenciones; P1–P4 nombradas en `graph.py`; la parada queda **escrita en la respuesta** | fotograma `05-ruta-react-completa.jpg` del registro 0039 |
| A2A | el resultado del especialista **cambia la cotización**: dos líneas de logística con etiqueta `C3` | el mismo fotograma |
| Seguridad | 401 sin sesión (llamado en vivo); el bloqueo **nombra el efecto que no ocurrió** | `graph.py:344` |
| Resiliencia | cuatro capas, y C7 **no inventa clima** cuando ninguna fuente responde | registro 0019 (se detuvo `tfc2-langgraph` de verdad) |
| Despliegue + registro | `id_ejecucion` de la respuesta cruza con la fila del registro | 17 columnas en `ejecuciones` |

Un solo fotograma cubre cuatro criterios de base. Conviene mostrarlo primero.

## Los siete huecos

Seis cerrados: los pasos de aprobación que el revisor no podía ejecutar, la pantalla que le decía a
los profesores que su credencial era compartida, dos conteos de pruebas viejos, el registro 0021
que parecía perdido, y siete incoherencias en los documentos vivos (ver
[`evidencias/0040-revision-final-pauta/`](../evidencias/0040-revision-final-pauta/EVIDENCIAS.md)).

**Abierto queda uno: el QA en vivo es del 2026-11-30.** No se cerró porque `tools/qa_entrega.py`
necesita una cuenta con la clave ya estrenada, y las de prueba se crean con `debe_cambiar=1` — el
mismo diseño que protege a los profesores. Lo tiene que lanzar el PM.

## Dos cosas que se corrigieron sobre la marcha, y vale registrar

**Un hallazgo de la primera pasada estaba mal planteado.** Se reportó que las filas de evidencia
apuntaban a una ruta retirada. Era falso: `POST /aprobar` del **gateway** existe y funciona; lo que
se retiró fue el formulario `/aprobar` del **monitor**. Dos cosas con el mismo nombre en capas
distintas. El problema real resultó más fino —el gateway escucha solo en 127.0.0.1, así que el
revisor no puede llamarlo— y se corrigió con eso en mente. La corrección quedó escrita dentro del
propio reporte, no borrada.

**Una cifra casi se cuela por inercia.** Al explicar por qué el registro 0021 no tiene carpeta se
iba a escribir «son 6 casos de prueba», que es lo que dice su respuesta. El archivo hoy tiene 14:
creció con trabajo posterior. Habría sido una cifra vieja dentro del párrafo que argumenta que las
salidas pegadas envejecen sin avisar. Se dejó sin número, y el hecho pasó a ser el argumento.

## Lo que queda aprendido

**Ninguno de los siete huecos estaba en el código.** Todos en lo que el proyecto dice de sí mismo:
un conteo viejo, una fila que describía un pasado, un texto que afirmaba algo falso sobre una
credencial, un diagrama al que le faltaba una fuente de datos.

El sistema llevaba días estable, con la suite verde y el servicio arriba. **La documentación es lo
que envejece, y envejece en silencio**: no falla nada, ninguna prueba se pone roja, ningún hook
avisa. La única forma de encontrarlo es volver a leerla contra lo que hay — que es exactamente lo
que hará quien nos evalúe.

Y el corolario práctico: **repetir una revisión no es trabajo repetido**. La segunda pasada, con
los mismos criterios y sobre el mismo sistema, encontró tres cosas que la primera no vio.
