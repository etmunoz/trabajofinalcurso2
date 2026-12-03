<!--encabezado-grupo-->
> **Archivo:** `evidencias/0042-alergenos-cotizar-y-secretos/EVIDENCIAS.md`  
> **Objetivo:** Lo que faltaba del reporte de Fabio: el filtro de las cotizaciones, las cuentas y la clave de Redis.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261203 · **Última modificación:** 20261203
<!--/encabezado-grupo-->

# Lo que quedó fuera de los PR #25 y #26

Fabio Durán reportó cinco cosas el 2026-12-03 y abrió dos PR. Este registro cubre **lo que esos PR
no tocan**, verificado uno por uno antes de escribir una línea de código.

| # de Fabio | Dónde se resuelve |
|---|---|
| 1 · GraphRAG no muestra el recorrido | **PR #26** |
| 2 · La evidencia dice algo que el sistema no hace | **PR #26** |
| 3 · Filtro de alérgenos | **PR #26 a medias** → el resto, acá |
| 4 · Hacen falta dos cuentas para el docente | **acá** |
| 5 · Clave de Redis versionada | **acá** |

## 1 · El filtro de alérgenos también fallaba en las cotizaciones

El PR #26 arregla `src/agente_catering/grafo.py`. **No toca `herramientas.py`**, y ahí vive
`platos_validos()`, que es lo que usa `verificar_restricciones` — la herramienta que aparece en la
ruta ReAct de **las cotizaciones**, no solo de las consultas al grafo.

Medido antes del arreglo:

```
['sin gluten','sin mani']  platos=23  CON MANÍ: []
['gluten','mani']          platos=40  CON MANÍ: ['Pollo con maní']
['maní']                   platos=40  CON MANÍ: ['Pollo con maní']
```

Una cotización podía incluir *Pollo con maní* para quien pidió excluir el maní, **según cómo se
hubiera escrito la restricción**, y sin ningún aviso.

Después:

```
['sin gluten','sin mani']  platos=23  CON MANÍ: —   no_reconocidas=[]
['gluten','mani']          platos=23  CON MANÍ: —   no_reconocidas=[]
['libre de gluten']        platos=23  CON MANÍ: —   no_reconocidas=[]
['sin lactosa']            platos=40  CON MANÍ: ['Pollo con maní']  no_reconocidas=['sin lactosa']
```

La última línea es la que más importa y no es un fallo: nadie pidió excluir maní ahí. Lo que cambió
es que el filtro **dice que no supo aplicar «sin lactosa»** en vez de devolver los 40 platos como si
cumplieran.

**El defecto de fondo era fallar abierto.** Un filtro de alérgenos que no entiende una restricción
no puede dejar pasar todo en silencio: o la aplica, o avisa.

**La forma canónica vive en `reglas.restriccion_canonica()`**, no duplicada en cada filtro. Tener la
misma regla escrita dos veces es exactamente lo que dejó uno arreglado y el otro no.

> Cuando el PR #26 se fusione, `grafo.py` debería pasar a usar ese mismo ayudante. Hoy no se toca
> para no chocar con su rama.

## 2 · Dos cuentas para el docente, y por qué no es comodidad

Fabio vio que su cuenta pasó a `supervisor` y el descuento del 15 % se confirmó directo, sin
aprobación. Es el comportamiento correcto para un supervisor — y por eso mismo **la aprobación
humana no se puede demostrar con una sola cuenta**:

- con una cuenta `supervisor`: se aprueba sola, y el revisor ve `confirmado` donde la evidencia
  promete `pendiente_aprobacion`;
- con una cuenta `vendedor` sola: llega al pendiente y **no puede resolverlo**.

Se agrega `USUARIO_PRUEBA_SUPERVISOR` / `CLAVE_PRUEBA_SUPERVISOR` al sembrado idempotente y a las
dos plantillas de entorno, y el README dice por qué se entregan dos.

## 3 · La clave de Redis estaba versionada, y el hook no podía verla

Confirmado en **tres** archivos, con el host real:

```
evidencias/0036-aprobacion-y-secretos/01-separacion.txt
respuestas/0036-aprobacion-y-secretos.md
tests/test_admin_usuarios.py
```

**La causa de que pasara desapercibida:** el escaneo de secretos excluye `*.md`, `tests/` y
`tools/` —razonable para claves de API falsas en pruebas— y **justamente ahí** estaban: en una
evidencia pegada y en un fixture.

Se tapan las tres y se agrega un **segundo patrón, sin esa exclusión**, para credenciales dentro de
una URL (`esquema://usuario:clave@host`), en el hook y en CI. Distingue marcadores de claves reales
por longitud y por una lista (`<…>`, `clave`, `secreta`, `define-…`, `...`), verificado en los dos
sentidos:

```
BLOQUEA   redis://default:<aqui-una-clave-real-larga>@nut-milk.redis.io:10484
BLOQUEA   postgresql://tfc2:<aqui-otra-clave-real>@localhost/tfc2
pasa      redis://default:<CLAVE-REDACTADA>@nut-milk.redis.io:10484
pasa      redis://user:clave@host
pasa      redis://localhost:6379/0
```

> Los dos primeros van con `<…>` **a propósito**: escritos con una clave de aspecto real, el hook
> bloquea este mismo archivo. Pasó al commitearlo, y es la mejor prueba de que funciona — la
> documentación de un escáner de secretos es un sitio tan bueno como cualquiera para filtrar uno.

> ### Tapar no es rotar
>
> La clave **sigue en el historial de git**, y ahí no se va a borrar sin reescribir la historia del
> repositorio. **Lo único que la neutraliza es rotarla** en el proveedor, actualizar
> `/etc/tfc2.env` y reiniciar. Queda pendiente para el PM: es una acción sobre infraestructura.

## Un error propio, mientras se escribía esto

La comprobación del escaneo terminaba en `sed`, que **siempre sale con código 0**. Escrita así,
dentro de un `if`, habría dado positivo siempre y **hecho fallar todas las corridas de CI**. El
resultado va ahora a una variable y el `if` mira si está vacía. Quedó anotado en el propio
`ci.yml`, porque es un error fácil de reintroducir.

## Pruebas

`tests/test_restricciones_alergenos.py` — 17 casos. El primero recorre **siete formas de escribir la
misma restricción** («sin mani», «sin maní», «SIN MANÍ», «libre de mani», «no mani», «mani»,
«maní»): antes solo una de las siete filtraba.

```
env -u PG_DSN uv run pytest -q  →  479 passed, 10 skipped   (eran 462)
```
