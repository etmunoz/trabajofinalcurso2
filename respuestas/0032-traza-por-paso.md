<!--encabezado-grupo-->
> **Archivo:** `respuestas/0032-traza-por-paso.md`  
> **Objetivo:** Resultado de las fases 1 y 2: traza por paso y rastro de las ejecuciones que no terminan.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Salida 0032 — Traza por paso (fases 1 y 2 de 5)

## 1 · Lo que no se podía responder

| Pregunta del PM | Antes |
|---|---|
| *¿qué está lento?* | solo el total de la ejecución: 9 s, sin saber de qué |
| *¿qué se cae dentro?* | `fallos` vivía en el estado del grafo y **nunca se guardaba** |
| *¿en qué parte se pega?* | **nada**: la fila se escribía en un nodo del final, así que una excepción en medio no dejaba ninguna fila |

Ese último punto ordenó el plan: **la traza existía solo si la petición terminaba bien**, es decir,
justo las ejecuciones que hay que investigar eran las que no dejaban rastro.

## 2 · Lo que se registra ahora

Una ejecución real, de principio a fin:

```
  #  paso                     tipo         ms  resultado
  1  guardia_entrada          nodo           0  ok
  2  clasificar               nodo           1  ok
  3  react_modelo             nodo           0  ok
  4  listar_platos            herramienta  200  ok     <- la herramienta, aparte
  5  herramientas             nodo         238  ok     <- el nodo que la contiene
  6  react_modelo             nodo           0  ok
  7  responder_consulta       nodo           0  ok
  8  registrar_ejecucion      nodo          11  ok
  9  guardia_salida           nodo           0  ok
```

Y una que **se cae en medio**, que antes dejaba cero filas:

```
estado    : error
desenlace : error en clasificar
error     : RuntimeError: la base se cayo

  #  paso              resultado  detalle
  1  guardia_entrada   ok
  2  clasificar        error      RuntimeError: la base se cayo
```

## 3 · Cómo está hecho

- **`src/observabilidad/traza.py`** · tabla `pasos` con clave natural `(id_ejecucion, orden)`: sin
  `SERIAL`/`AUTOINCREMENT`, que se escriben distinto en PostgreSQL y SQLite, e imposible duplicar
  un paso.
- **`cronometrar()`** envuelve cada nodo en **un solo lugar** —el bucle que los registra en el
  grafo— en vez de instrumentar doce funciones a mano. Mide, anota, y **vuelve a lanzar**: la traza
  observa, no decide.
- **Cada herramienta se cronometra por separado**, que es donde se va el tiempo de verdad (200 ms
  de los 238 del nodo, arriba). Y su error queda en la traza, no solo en el texto que ve el modelo.
- **La fila de `ejecuciones` se abre al empezar**, en `en_curso`. El id lo crea el **gateway** antes
  de invocar: así los pasos cuelgan de ella desde el primer nodo y, si el grafo lanza, hay una fila
  donde anotar dónde se cortó.
- **`registro.en_curso()`** lista las que nunca cerraron: se pegaron o el proceso murió. Hoy eran
  invisibles, y son la explicación de un *"se quedó cargando"*.
- **`lentitud()`** agrupa por paso con p50/p95/máximo y cuenta errores. Agrupa en Python a
  propósito: los percentiles se escriben distinto en los dos backends.
- **`podar()`** borra el detalle viejo. El resumen por ejecución queda intacto: se pierde el paso a
  paso de hace semanas, que ya no sirve para mejorar nada.

### El cambio de esquema, que era el riesgo real

`ejecuciones` ya tiene datos en producción y había que agregarle tres columnas. `conn()` aplica su
DDL **dentro** del `try` que cae a InMem: un `ALTER` que no aplica —porque la columna ya está, o
porque SQLite no soporta `IF NOT EXISTS` en `ADD COLUMN`— habría mandado **todo el almacén a
memoria en silencio**, y eso se ve como *"se perdieron los datos"*.

Por eso se agregó **`almacen.migrar()`**: cada sentencia en su propio `try`, y si no aplica se
ignora. No puede tumbar la aplicación.

## 4 · El bug que cazó la prueba de integración

`registrar_ejecucion` cerraba el contador de pasos **dentro** del nodo. Pero ese nodo todavía tiene
que anotarse a sí mismo, y después corre `guardia_salida`: el orden volvía a 1, los dos últimos
pasos **chocaban con la clave primaria** y se perdían **en silencio**, porque `registrar()` no
lanza nunca.

**Las 22 pruebas unitarias pasaban.** Lo cazó la que corre el **grafo de verdad** y cuenta los
pasos.

Y eso deja ver el contrapeso del diseño: la regla *"la traza nunca lanza"* es correcta —un sistema
de observabilidad que tumba lo observado es peor que no tenerlo— pero vuelve **invisible un error
propio**. Por eso la prueba de integración no es un lujo: es la única que mira el resultado.

Corregido: el ciclo de vida lo cierra el **gateway**, que es su dueño, y hay regresión que exige
órdenes `1..N` sin huecos ni repetidos.

## 5 · Verificación

```
env -u PG_DSN uv run pytest -q   ->  394 passed, 10 skipped   (venía de 368)
tests/test_traza.py             ->  26 pruebas
```

## 6 · Nivel de estado (reglas §7)

**3/3** para el código y las pruebas. **0/3 en servicio**.

## 7 · Lo que sigue

- **Fase 3** · salud de los servicios externos (`externos`): Gemini, Open-Meteo, met.no, A2A, MCP,
  SMTP, Redis, con ms y resultado. Responde *"qué servicio externo no funciona"* **con historia**.
- **Fase 4** · el visor: línea de tiempo por ejecución, lentitud con p50/p95, salud externa.
- **Fase 5** · auditoría de la administración: quién cambió qué.
