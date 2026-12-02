<!--encabezado-grupo-->
> **Archivo:** `respuestas/0034-visor-auditoria.md`  
> **Objetivo:** Resultado de las fases 4 y 5: el visor del monitor y la auditoría de cambios.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Salida 0034 — El visor y la auditoría (fases 4 y 5 de 5)

Decisión completa en [ADR-0005](../docs/decisiones/ADR-0005-observabilidad.md).

## 1 · Las rutas nuevas, todas de lectura

| Ruta | Qué contesta |
|---|---|
| `/ejecuciones` | lista filtrable por estado; cada id enlaza a su traza |
| `/ejecucion?id=…` | **la línea de tiempo**: cada paso con sus ms, y los terceros de esa ejecución |
| `/lentitud` | *¿qué está lento?* — p50/p95 por paso |
| `/externos` | *¿qué servicio externo no funciona?* — con historia |
| `/auditoria` | *¿quién cambió qué?* |

Son de **lectura**, así que las ve también un `lector` (ADR-0004). Eso es deliberado: investigar
una ejecución es justo lo que un revisor necesita poder hacer, y si el visor quedara solo para
admins el rol de revisión no serviría para lo que se creó.

## 2 · La vista que vale el trabajo

```
Ejecución 20261202-093012  ·  terminada  ·  ok (P1)  ·  3103 ms  ·  cotizar  ·  ana

  #  paso                     tipo              ms
  1  guardia_entrada          nodo               2
  2  clasificar               nodo             410
  5  react_modelo             nodo             680
  6  costear_menu             herramienta     1800   <-- acá está el tiempo
  7  consultar_clima_evento   herramienta       60   error: TimeoutError
 10  armar_cotizacion         nodo             120
```

El total eran 3103 ms y **1800 fueron `costear_menu`**. Eso no se podía saber, y es exactamente lo
que hace falta para decidir qué mejorar.

Y debajo, **las llamadas a terceros de esa misma ejecución**: Gemini 680 ms, el A2A fallando con
`TimeoutError`, Open-Meteo 150 ms. Por eso la fase 3 ataba cada llamada a su ejecución: sin eso
serían dos historias sueltas.

## 3 · La auditoría

Cada acción que cambia datos, con quién la hizo, en los **dos** sitios:

```
ezequiel   administracion  /usuarios/rol        gustavo         ok
ezequiel   administracion  /usuarios/add        vendedor        ok    clave=(oculto)
cristobal  administracion  /usuarios/baja                       RECHAZADO
ezequiel   monitor         /aprobar             cotizacion 12   ok
ezequiel   monitor         /config              SMTP_PASS       ok    secreto reemplazado
```

Dos decisiones:

- **Los intentos rechazados también quedan.** Un revisor empujando la puerta es información, no
  ruido. Y si alguien insiste, se ve.
- **Nunca se guarda el valor de un secreto.** Queda que alguien cambió `SMTP_PASS`, no cuál es. Si
  guardara los valores, el historial de cambios sería el peor lugar del sistema. Hay una prueba por
  cada campo sensible: `clave`, `nueva`, `smtp_pass`, `api_key`, `valor`, `token`.

Y **la poda no la toca**: `pasos` y `externos` caducan —el paso a paso de hace un mes ya no sirve
para mejorar nada— pero *"quién cambió la allowlist"* no caduca.

## 4 · Lo que encontró una prueba

`registro.ejecuciones()` **propaga** si la base falla —y está bien que lo haga, para quien necesita
saber que falló—. Pero las vistas lo llamaban directo, así que **un problema de base tumbaba el
visor con un 500**: justo cuando uno querría mirarlo.

Lo encontró `test_una_vista_no_puede_tumbar_el_monitor`, no el despliegue. Ahora el visor envuelve
esas consultas: una vista degradada que dice *"sin registros (o el registro no responde)"* es mejor
que un 500.

## 5 · Verificación

```
env -u PG_DSN uv run pytest -q              ->  435 passed, 10 skipped   (venía de 406)
tests/test_visor_observabilidad.py          ->  21 pruebas
```

Y una muestra renderizada de las siete vistas, con datos de ejemplo, para revisar el diseño sin
desplegar.

## 6 · Nivel de estado (reglas §7)

**3/3** para el código y las pruebas. **0/3 en servicio**.

## 7 · Las cinco fases, cerradas

| Fase | Qué contesta | PR |
|---|---|---|
| 1 · Traza por paso | *¿qué está lento?* | #17 |
| 2 · Rastro de lo que no termina | *¿en qué parte se pega?* | #17 |
| 3 · Salud externa | *¿qué servicio externo no funciona?* | #18 |
| 4 · El visor | mostrarlo | este |
| 5 · Auditoría | *¿quién cambió qué?* | este |

## 8 · Lo que queda honestamente pendiente

- **La poda es manual.** `traza.podar()` existe y nadie la llama sola. `pasos` crece ~10 filas por
  petición, en una instancia de PostgreSQL **compartida**. Hace falta una tarea programada, o
  llamarla al cerrar la ejecución una vez al día.
- **El costo de medir no está cuantificado.** Cada paso es un INSERT; con este volumen es
  despreciable frente a una llamada de red, pero es una afirmación y no una medición.
- **La auditoría no es inviolable**: un `admin` puede borrar filas por SQL. Es rastro de uso normal,
  no cadena de custodia.
