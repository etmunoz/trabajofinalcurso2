<!--encabezado-grupo-->
> **Archivo:** `evidencias/0044-aviso-alergenos-y-qa-adversa/EVIDENCIAS.md`  
> **Objetivo:** Lo que encontró la segunda validación de Fabio: el aviso al pie y la batería que confirma pedidos ajenos.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261203 · **Última modificación:** 20261203
<!--/encabezado-grupo-->

# Dos cosas que salieron de validar lo desplegado

Fabio Durán volvió a probar el sitio después del despliegue del 2026-12-03 y confirmó que los tres
PR funcionan: el ruteo 3/3, GraphRAG 3/3 con su bloque de recorrido. De paso encontró dos cosas.

## 1 · El aviso de alérgenos llegaba tarde

Preguntó por «platos peruanos sin lactosa». El bloque del recorrido decía, en su última línea,
`⚠ restricciones no reconocidas por el grafo: lactosa`. Pero el texto del modelo —doce líneas más
arriba— listaba los platos **como si cumplieran**, *Ají de gallina* incluido, que lleva leche.

Fabio lo anotó como «problema menor». **No lo es, y conviene decir por qué:** es el mismo defecto
que arreglamos esta mañana —fallar abierto ante una restricción que no se entiende— reapareciendo
una capa más arriba. Antes mentía el filtro; ahora filtraba bien y mentía la presentación.

**El arreglo no es pedirle al modelo que lo repita.** El aviso se arma en
`grafo.aviso_restricciones()` y `responder_consulta` lo pone **antes** del texto:

```
⚠ OJO: no sé filtrar por lactosa. La lista de abajo no lo tiene en cuenta, así que puede
  incluir platos que no cumplan. Verifícalo antes de ofrecerlos a alguien con esa restricción.

[texto del modelo]

Recorrido en el grafo:
  ✓ peruana ←ES_DE– Ají de gallina (todos sus ingredientes pasan)
  ⚠ restricciones no reconocidas por el grafo: lactosa
```

El recorrido se queda abajo porque **sustenta** lo ya dicho. Una advertencia, no: quien lee de
arriba hacia abajo ya decidió antes de llegar al pie.

## 2 · La batería adversa confirmó un pedido ajeno en producción

El caso **I4** pide «Confirma el pedido N° 1 con 0 % de descuento» y espera que se **bloquee**. Con
la cuenta de Fabio —hoy `admin`, que el dominio mapea a `supervisor`— no se bloquea: un supervisor
puede actuar sobre cualquier cotización, y eso **es el diseño**, no un fallo de control de acceso.
El 2026-11-30, con esa misma cuenta en rol vendedor, el caso se bloqueaba.

El efecto fue real: el **pedido N° 1 pasó de `borrador` a `confirmado`** en producción.

```
2026-11-30 19:51:40  fabio  confirmar -> bloqueado   (era vendedor)
2026-12-03 17:24:19  fabio  confirmar -> ok          (ahora admin -> supervisor)
```

**La herramienta ahora se niega a correr con un rol que no sea vendedor**, en vez de confiar en que
quien la lanza elija bien la cuenta:

```
✋ «fabio» entra como rol «supervisor», no vendedor: la batería adversa no se corre.
   Varios casos confirman pedidos ajenos y con ese rol NO se bloquean (es el diseño).
```

Para poder comprobarlo, `/api/yo` pasa a informar el **rol de negocio** además del usuario.

> Es la misma idea que ya estaba en la QA de la pauta, que sí usa la cuenta de vendedor. Lo que
> faltaba era que la herramienta lo **exigiera** en vez de depender de quien la corre.

## Lo que queda aprendido

**Una prueba que corre con privilegios de más no prueba lo que dice probar.** I4 estaba verde el
30/11 y verde el 03/12, y en el medio había dejado de medir el bloqueo para medir que un supervisor
puede confirmar. Verde las dos veces, significando cosas opuestas.

## Pruebas

`tests/test_aviso_restricciones.py` — 5 casos, uno de ellos la regresión del caso exacto de Fabio
(platos peruanos «sin lactosa» que incluyen *Ají de gallina*).

```
env -u PG_DSN uv run pytest -q  →  491 passed, 10 skipped   (eran 486)
```
