<!--encabezado-grupo-->
> **Archivo:** `evidencias/0040-revision-final-pauta/EVIDENCIAS.md`  
> **Objetivo:** Las dos pasadas de contraste con la pauta y qué pasó con cada hueco que encontraron.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261203 · **Última modificación:** 20261203
<!--/encabezado-grupo-->

# Revisión final contra la pauta — dos pasadas

Dos contrastes independientes de `docs/Pauta_tarea_final_Curso_2.pdf` con lo que hay en el
repositorio y en el servicio desplegado. **Se conservan como se escribieron**: son el estado en ese
momento, no un resumen de hoy. Lo que pasó después está en la tabla de abajo.

| Documento | Cuándo | Qué revisó |
|---|---|---|
| [`01-primera-pasada.md`](01-primera-pasada.md) | 2026-12-02 | Base y ampliaciones criterio por criterio, contra código, evidencias y llamadas en vivo |
| [`02-segunda-pasada.md`](02-segunda-pasada.md) | 2026-12-03 | Lo que la primera no miró: bitácora, enlaces internos, contenido del eval, deuda marcada |

**Veredicto de las dos:** la base (3,0) y las seis ampliaciones declaradas (+3,0) están demostradas.
Lo que faltaba no eran puntos.

## Qué pasó con cada hueco

| Hueco | Encontrado en | Estado |
|---|---|---|
| **C** · pasos de aprobación que el revisor no puede ejecutar (el gateway solo escucha en 127.0.0.1) | 1ª | ✅ corregido · `e731251` |
| **D** · confirmar que `cristobal` y `jose` existen | 1ª | ✅ confirmado por el PM |
| **B** · la pantalla de estreno de clave le decía a los profesores que su credencial era compartida | 1ª → precisado en la 2ª | ✅ corregido, desplegado y en servicio · `f791434` |
| Conteos de pruebas viejos en README y `adopcion_ingenieria.md` | 2ª | ✅ corregido · `ff858c1` |
| El registro 0021 sin carpeta parecía un registro perdido | 2ª | ✅ explicado en el README · `9c2a203` |
| Siete incoherencias en los documentos vivos (aprobación en el monitor, voz pendiente, `SUPERVISOR_USUARIO`, Basic Auth, «5 ampliaciones», MET Norway fuera del diagrama, referencias de 2026-11-28) | barrido posterior | ✅ corregido · `4d605fc` |
| **A** · el QA en vivo sigue siendo del 2026-11-30 | 1ª y 2ª | ✅ **cerrado el 2026-12-03: 20/20 contra el desplegado** |

## El pendiente se cerró el mismo día

`tools/qa_entrega.py` corrió contra el sitio desplegado: **20/20**
([`../entrega/qa_vivo_20261203_1535.json`](../entrega/qa_vivo_20261203_1535.json)).

Para desbloquearlo se crearon dos cuentas temporales, `qa_cliente` y `qa_supervisor`, **ya
eliminadas**: no quedan credenciales vivas de la prueba. El obstáculo era real y de diseño —las
cuentas de prueba se crean con `debe_cambiar=1` y la API responde 409 hasta estrenar la clave—, el
mismo mecanismo que protege a los profesores.

**La corrida sirvió para más que confirmar.** Con dos cuentas se pudo ampliar la herramienta y
cerrar el ciclo de la aprobación humana **por la ruta que el docente sí puede repetir**, que hasta
entonces solo estaba demostrado contra el endpoint del gateway (127.0.0.1, inalcanzable desde
fuera):

```
pedido N° 36 · descuento 15 %             -> pendiente_aprobacion
el cliente entra a /aprobaciones          -> 403
el cliente se aprueba a sí mismo          -> 403, y la cotización SIGUE pendiente
el supervisor decide en la administración -> confirmado, aprobado_por: qa_supervisor
```

La tercera línea es la que más vale: comprueba **el efecto que no ocurrió**, no solo el código de
estado. Un 403 por sí solo no prueba que nada se escribió.

**Y la primera corrida falló por culpa de la herramienta, no del sistema**: daba 14/16 porque el
login de la administración se comprobaba contra 302 cuando esa app redirige con **303** (el sitio
usa 302). Lo encontró la ejecución en vivo, no una revisión de código — el regex del token CSRF sí
se había verificado contra el HTML real, pero el código de redirección se dio por sentado.

## Lo que dejaron las dos revisiones

Entre ambas salieron siete huecos y **ninguno estaba en el código**: todos en lo que el proyecto
dice de sí mismo. Un conteo viejo, una fila que describía un pasado, un texto que afirmaba algo
falso sobre una credencial, un diagrama al que le faltaba una fuente.

El sistema llevaba días estable. **La documentación es lo que envejece, y envejece en silencio**:
nada falla, ninguna prueba se pone roja. La única forma de encontrarlo es volver a leerla contra lo
que hay — que es exactamente lo que hará quien nos evalúe.
