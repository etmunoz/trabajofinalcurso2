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
| **A** · el QA en vivo sigue siendo del 2026-11-30 | 1ª y 2ª | ⬜ **abierto** |

## El único pendiente, y por qué no se cerró acá

`tools/qa_entrega.py` necesita una cuenta de rol vendedor **con la clave ya estrenada**. Las dos de
prueba (`vendedor`, `comprador`) se crean con `debe_cambiar=1`, y con esa marca la API responde:

```
POST /api/consulta  →  409 {"error": "debe cambiar su clave"}      (src/canales/web.py:591)
```

No es un defecto: es el mismo diseño que protege a los profesores. Pero significa que **lo tiene
que lanzar quien pueda usar una cuenta con la clave ya definida**:

```bash
QA_USUARIO=<cuenta con clave ya estrenada> QA_CLAVE=<su clave> \
  uv run python tools/qa_entrega.py
```

Conviene que **no** sea supervisor: una prueba pide 15 % de descuento y espera
`pendiente_aprobacion`; un supervisor lo aprobaría solo y esa prueba dejaría de medir lo que mide.

> Escribe cotizaciones reales en la base de producción, igual que la corrida del 2026-11-30.

## Lo que dejaron las dos revisiones

Entre ambas salieron siete huecos y **ninguno estaba en el código**: todos en lo que el proyecto
dice de sí mismo. Un conteo viejo, una fila que describía un pasado, un texto que afirmaba algo
falso sobre una credencial, un diagrama al que le faltaba una fuente.

El sistema llevaba días estable. **La documentación es lo que envejece, y envejece en silencio**:
nada falla, ninguna prueba se pone roja. La única forma de encontrarlo es volver a leerla contra lo
que hay — que es exactamente lo que hará quien nos evalúe.
