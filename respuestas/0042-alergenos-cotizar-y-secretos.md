<!--encabezado-grupo-->
> **Archivo:** `respuestas/0042-alergenos-cotizar-y-secretos.md`  
> **Objetivo:** Qué cubren los PR de Fabio, qué faltaba y cómo se cerró.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261203 · **Última modificación:** 20261203
<!--/encabezado-grupo-->

# Respuesta 0042 — Tres huecos entre un buen reporte y dos buenos PR

## Resumen

Los cinco hallazgos de Fabio son **reales**: los cinco se reprodujeron. Sus PR #25 y #26 cubren dos
y medio. Este PR cierra el resto, y en el camino aparecieron tres cosas que su reporte no decía.

## El hallazgo que creció al verificarlo

Fabio encontró el filtro de alérgenos roto en el grafo. **El mismo defecto está en el camino de las
cotizaciones** (`platos_validos`, detrás de `verificar_restricciones`), que su PR no toca:

```
['gluten','mani']  ->  platos=40  CON MANÍ: ['Pollo con maní']
```

Una cotización podía llevar un plato con maní a quien pidió excluirlo, según **cómo se escribiera**
la restricción, sin aviso. Arreglarlo solo en el grafo habría dejado abierto el camino que de verdad
le llega al cliente.

**Por qué pasó:** la misma regla estaba escrita dos veces, en dos módulos. Ahora vive una sola vez,
en `reglas.restriccion_canonica()`.

**Y el criterio que cambió:** el filtro **fallaba abierto**. Ante algo que no entendía, devolvía
todo como si cumpliera. Ahora lo dice (`no_reconocidas`), que es la diferencia entre «no aplica» y
«no sé aplicarla».

## Un matiz y una discrepancia, dichos con nombre

**Matiz.** Fabio escribió que los 10 platos chinos usan el almacén asiático. Son **5 por el almacén
y 5 por gluten**. Su conclusión —no hay plato chino posible, y la evidencia mentía— es correcta; el
motivo que daba, parcial. Importa porque la evidencia nueva escribe ese motivo.

**Discrepancia.** Ordenó los cinco de más a menos grave y puso el filtro tercero. Va primero: los
demás cuestan puntos, ese entrega comida con un alérgeno que se pidió excluir. Se lo dijimos.

## La clave de Redis: el hook no podía verla

Estaba en tres archivos versionados. **La causa no es que el escaneo fuera débil, sino dónde no
miraba**: excluye `*.md`, `tests/` y `tools/` —sensato para claves falsas de prueba— y ahí estaba,
en una evidencia pegada y en un fixture.

El patrón nuevo para credenciales en URL **no tiene esa exclusión**, y distingue marcadores de
claves reales por longitud y por lista. Probado en los dos sentidos: que bloquee una real y que deje
pasar `redis://user:clave@host`.

**Tapar no es rotar.** La clave sigue en el historial de git. Lo único que la neutraliza es rotarla
en el proveedor; queda para el PM.

## Un error propio, antes de que llegara a CI

La comprobación del escaneo terminaba en `sed`, que siempre sale con 0: dentro de un `if` habría
dado positivo siempre y **roto todas las corridas de CI**. Lo descubrió una verificación que daba
«🛑 queda algo» sobre un repositorio que estaba limpio. Corregido, y anotado en el `ci.yml` porque
es fácil de reintroducir.

## Lo que queda aprendido

**Un reporte ajeno se verifica, no se ejecuta.** Los cinco hallazgos eran ciertos, pero verificarlos
encontró un cuarto camino afectado, corrigió un motivo y reordenó la gravedad. Aceptarlos sin
reproducirlos habría dejado el defecto más serio a medio arreglar — y nadie se habría enterado,
porque el grafo quedaba verde.

**Y una regla escrita dos veces se arregla una sola vez.** El filtro del catálogo y el del grafo
tenían la misma lógica duplicada; por eso un PR arregló uno y dejó el otro. Ahora comparten el
ayudante.

## Pendiente, fuera de este PR

1. **Rotar la clave de Redis** en el proveedor y actualizar `/etc/tfc2.env`. Es del PM.
2. **Colisión de numeración:** el PR #25 trae un registro `0040` y `main` ya tiene el `0040`
   (revisión de la pauta). Hay que renumerar al fusionar.
3. **Cuando el #26 se fusione**, `grafo.py` debería pasar a usar `reglas.restriccion_canonica()`.
