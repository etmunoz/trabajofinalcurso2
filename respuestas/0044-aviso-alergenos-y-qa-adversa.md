<!--encabezado-grupo-->
> **Archivo:** `respuestas/0044-aviso-alergenos-y-qa-adversa.md`  
> **Objetivo:** Qué se arregló de la validación de Fabio y qué queda por decidir sobre el pedido N° 1.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261203 · **Última modificación:** 20261203
<!--/encabezado-grupo-->

# Respuesta 0044 — Un aviso que llegaba tarde y una prueba con privilegios de más

## Resumen

La validación de Fabio confirmó que los tres PR del día funcionan en vivo. De los dos problemas que
encontró, uno lo clasificó como menor y **no lo es**; el otro dejó un dato cambiado en producción.

## El «problema menor» era el mismo de la mañana

Platos peruanos «sin lactosa»: el grafo avisaba al pie que no sabía filtrar lactosa, y el texto del
modelo, arriba, listaba *Ají de gallina* —que lleva leche— como si cumpliera.

Es **fallar abierto** otra vez, una capa más arriba: por la mañana mentía el filtro, ahora filtraba
bien y mentía la presentación. Y no se arregla pidiéndole al modelo que repita el aviso: se arma
determinísticamente y va **antes** del texto, porque una advertencia de alérgenos al pie llega
después de que el lector ya decidió.

## El pedido N° 1, revisado

Es **de `ezequiel`**, no de un tercero. Pasó de `borrador` a `confirmado`; el total y el descuento
no cambiaron y no se creó una versión nueva. El historial es nítido:

```
2026-11-30 19:51:40  fabio  confirmar -> bloqueado   (era vendedor)
2026-12-03 17:24:19  fabio  confirmar -> ok          (ahora admin -> supervisor)
```

**Lo que sí importa:** la fila 4b de `evidencias/entrega/EVIDENCIAS.md` afirma que esa cotización
queda *«antes = después (`borrador`, 0 %)»*. Hoy dice `confirmado`, así que un revisor que la mire
encuentra una contradicción con la evidencia. **Queda para el PM decidir si se revierte a
`borrador`** —es un cambio de un campo— o si se reescribe esa fila.

## La causa, y por qué la prueba seguía verde

El caso I4 espera que confirmar un pedido ajeno **se bloquee**. Con rol supervisor no se bloquea, y
eso es el diseño. Resultado: **I4 estaba verde el 30/11 y verde el 03/12 significando cosas
opuestas** — una vez que el bloqueo funciona, otra que un supervisor puede confirmar.

Una prueba que corre con privilegios de más no prueba lo que dice probar, y no se queja. Ahora la
herramienta **se niega a correr** si el rol no es vendedor, y `/api/yo` informa el rol de negocio
para que pueda comprobarlo.

## Lo que Fabio no pudo hacer, y está bien

No repitió el fallo provocado ni la memoria tras reinicio: las dos exigen detener servicios en la
VPS. Es correcto que no las haya forzado desde fuera. Esas dos quedan para una pasada con acceso al
servidor, y ya están demostradas en el registro 0019.

## Lo que queda aprendido

**Verde no es lo mismo que correcto.** Lo más incómodo de este reporte no es el dato cambiado: es
que una prueba cambió de significado sin cambiar de color, y solo se notó porque alguien miró el
efecto en producción en vez de la columna de resultados.
