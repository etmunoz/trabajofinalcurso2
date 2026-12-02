<!--encabezado-grupo-->
> **Archivo:** `respuestas/0037-contraste-pauta.md`  
> **Objetivo:** Resultado del contraste con la pauta: un error propio, una ampliación sin declarar y un riesgo de reproducibilidad.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Salida 0037 — Lo que apareció al leer la pauta

## 1 · La pauta no pide la voz. Lo dije mal, muchas veces

```
"voz" en las 4 páginas:        0
"audio":                       0
"grabación":                   0
"micrófono":                   0
```

La exigencia sale de **`REQ-ALC-03`**, marcado **`[D]` — Decidido por el grupo**. Es de nuestra
propuesta, no del docente.

Durante días le repetí al PM que *"la evidencia de voz es lo único que falta de la entrega"* y que
*"la rúbrica la pide"*. **Lo segundo era falso.** Lo tomé de nuestros propios documentos en vez de
la fuente, y lo repetí hasta que él pidió contrastarlo.

**Qué cambia:** la grabación pasa de bloqueante a deseable. Vale hacerla —el canal funciona— pero
**no cuesta nota**. Corregido en `evidencias/entrega/EVIDENCIAS.md` y en
`docs/EVIDENCIA-DE-VOZ.md`, donde ahora lo primero que se lee es que la pauta no la pide.

## 2 · Había una ampliación construida y sin declarar

La pauta lista **seis** ampliaciones con tope **+3,0**. Se declaraban **cinco**, que ya sumaban
exactamente el tope. La sexta —*"Rendimiento, costo u observabilidad avanzada"*— pide:

> *"comparación antes y después con las mismas entradas, **o diagnóstico de un problema concreto
> mediante trazas y métricas**"*

Eso es literalmente lo que se construyó en los registros 0032–0034, y la prueba ya existía: una
consulta de **3884 ms** donde la línea de tiempo muestra que **1675 ms (43 %) son el nodo
`clasificar`** — dato que antes no existía porque solo se guardaba el total.

**Declararla no cuesta trabajo y es un seguro.** La pauta dice que *"un extra fallido no descuenta
puntos de la base"*: con cinco, si una no convence al revisor, el total baja a +2,5. Con seis, se
mantiene en +3,0.

En `MEJORAS_FUTURAS` figuraba como *"RESERVA observabilidad ⬜ PENDIENTE"*, cuando estaba desplegada.

## 3 · El revisor no podía repetir la prueba de memoria

La pauta es explícita sobre cómo se revisa:

> *"La persona revisora… **repetirá las pruebas de las ampliaciones que el grupo declare**."*

La memoria persistente estaba documentada como *"cotizar → **reiniciar `tfc2-api`** → modificar"*.
**El revisor no puede reiniciar servicios.** Habría intentado repetirla y no habría podido.

Y al mirarlo apareció algo peor: **el identificador del hilo vivía en `sessionStorage`**, que muere
al cerrar el navegador. Un revisor que cerrara y volviera habría empezado un hilo nuevo y
concluido que **la memoria no funciona** — en una ampliación que sí funciona.

**Arreglado:** el hilo pasa a `localStorage` y sobrevive al cierre. El **historial visible** sigue
en `sessionStorage`, **a propósito**: al volver, el chat aparece **vacío** y el agente **igual
recuerda**.

Esa asimetría es la parte que convence. Si el historial también se restaurara, alguien podría
pensar que recuerda el navegador. Vacío, la única explicación es que el estado está en PostgreSQL.

## 4 · Lo que ya estaba bien

- **Los seis criterios de la base**, con evidencia. La pauta pide *"un registro simple"* para el
  despliegue; hay ese registro **y** la traza paso a paso.
- **La ficha mínima**: las seis secciones que pide están en el README.
- **Credenciales**: *"no incluyan claves en el repositorio"* — cumplido, y el hook lo fuerza. Las
  cuentas `cristobal` y `jose` son exactamente lo que la pauta sugiere.
- **n8n (+1,0)**: no implementado y no hace falta — el tope ya está cubierto.

## 5 · Verificación

```
env -u PG_DSN uv run pytest -q   ->  444 passed, 10 skipped
pauta leída                      ->  4 páginas, completas
```

## 6 · Lo que me llevo

**Leí lo que nuestros documentos decían de la pauta, y no la pauta.** Durante semanas eso se
propagó: una afirmación falsa —*"la rúbrica pide la voz"*— llegó a `evidencias/entrega`, a la
especificación y a cada resumen que le di al PM, ganando credibilidad por repetición.

La fuente estaba a un `Read` de distancia, en el mismo repositorio, desde el primer día.
