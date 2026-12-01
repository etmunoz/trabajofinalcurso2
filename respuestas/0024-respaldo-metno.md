<!--encabezado-grupo-->
> **Archivo:** `respuestas/0024-respaldo-metno.md`  
> **Objetivo:** Resultado del registro 0024 — el respaldo de pronóstico, qué se construyó y qué falta.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261201 · **Última modificación:** 20261201
<!--/encabezado-grupo-->

# Salida 0024 — MET Norway como respaldo del pronóstico

Prompt: [`prompts_ejecutados/0024-respaldo-metno.md`](../prompts_ejecutados/0024-respaldo-metno.md) ·
Evidencia: [`evidencias/0024-respaldo-metno/`](../evidencias/0024-respaldo-metno/) ·
Decisión: [`ADR-0003`](../docs/decisiones/ADR-0003-respaldo-de-pronostico.md)

## 1 · Qué se construyó

- **`metno.py`** — pronóstico de met.no con **el mismo contrato** que `openmeteo.pronostico()`. Los
  símbolos se traducen a **códigos WMO**, así que el texto de la condición es el de siempre y la
  regla C1 sigue disparando sin tocar nada aguas abajo.
- **`fuentes.py`** — el **punto único** del clima: Open-Meteo primero, met.no de respaldo, y la
  clave `fuente` en la respuesta para que la degradación quede escrita.

El clima se pedía desde **cinco** sitios dispersos; ahora todos pasan por el mismo punto. Se dejó
fuera `tools/qa_mcp.py` a propósito: usa Open-Meteo como **control** para detectar clima inventado,
y debe seguir contrastando contra la fuente directa.

## 2 · Verificación (lo PROBADO)

**Los dos caminos, observados en producción el mismo día, sin simular nada:**

| Momento | Open-Meteo | `fuentes` eligió |
|---|---|---|
| ≈11:30 | 503 overloaded | **met.no** — con datos correctos |
| ≈11:50 (se recuperó solo) | 200 | **open-meteo** |

Suite: **285 → 309** (24 tests nuevos, herméticos).

## 3 · El bug que más importa

La primera versión daba **101,5 mm** de lluvia en un día para Mendoza. met.no entrega puntos
**horarios** que llevan `next_1_hours` **y** `next_6_hours` a la vez durante ~2,5 días (medido: 90
puntos, 59 con ambos). Sumar el de 6 h en cada uno contaba la misma ventana **seis veces**.

Lo grave no es el número: es que **habría cambiado cotizaciones reales**. Con la lluvia inflada,
C1 (carpa **obligatoria**, con costo) se habría disparado en días secos. Y es invisible —no lanza,
no rompe ningún test genérico— salvo que uno se pregunte si la cifra es *plausible*.

Corregido y fijado con un test de regresión.

## 4 · Nivel de estado (reglas §7)

**3/3** para el módulo y la cadena: probados contra la API real desde la VPS, con los dos caminos
observados y la suite medida. **0/3 en servicio**: los procesos **no** se han reiniciado, así que
siguen usando la fuente única.

## 5 · Pendiente

- **Reiniciar** `tfc2-langgraph`, `tfc2-api` y `tfc2-mcp` (y `tfc2-fichas` después, que se cae con
  langgraph). Es del PM.
- **`METNO_USER_AGENT` en `/etc/tfc2.env`**: hay un valor por defecto razonable en el código, pero
  conviene fijarlo con el contacto real del grupo — met.no bloquea los User-Agent genéricos.
