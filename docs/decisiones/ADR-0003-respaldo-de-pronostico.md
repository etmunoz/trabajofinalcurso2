<!--encabezado-grupo-->
> **Archivo:** `docs/decisiones/ADR-0003-respaldo-de-pronostico.md`  
> **Objetivo:** Decisión de arquitectura — segunda fuente de pronóstico (MET Norway) como respaldo.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261201 · **Última modificación:** 20261201
<!--/encabezado-grupo-->

# ADR-0003 · MET Norway como respaldo del pronóstico

- **Estado:** ACEPTADA (2026-12-01). Implementada en `src/agente_meteorologia/{metno,fuentes}.py`.
- **Decide:** el PM (Ezequiel Muñoz).

## Contexto

El 2026-12-01, Open-Meteo devolvió durante horas:

```
503  {"reason":"The service is overloaded","error":true}
```

El clima se pedía desde **cinco** sitios —el especialista A2A, el agente de catering, el servidor
MCP propio, `meteo_mcp` y sus herramientas— y **todos** dependían de esa única fuente. El efecto:
*todas* las cotizaciones salían con **C7** (sin pronóstico) y ninguna regla climática se activaba.

El sistema degradó correctamente —no inventó clima, aplicó C7 y lo dejó registrado— pero para una
revisión eso significa que el docente no vería **ninguna** de las reglas C1–C6 en vivo.

## Decisión

Una **segunda fuente**, con el mismo criterio que guió el ADR-0002: **sin clave que pueda caducar
o revocarse**.

| | Fuente | Por qué en ese lugar |
|---|---|---|
| 1 | **Open-Meteo** | Entrega `prob_lluvia`, que C1 y C2 usan en su forma más sensible |
| 2 | **MET Norway** (`api.met.no`) | Sin clave, **instituto meteorológico público** con términos estables |

Se concentran en **`fuentes.pronostico()`**, el punto único por el que ahora pasa todo. Devuelve lo
mismo de siempre **más** la clave `fuente`, para que la degradación quede escrita y nadie adivine de
dónde salió un dato.

### Por qué se descartó wttr.in

Tiene `chanceofrain`, que era tentador. Pero da **3 días** de horizonte cuando el especialista
trabaja con 7 y la regla L2 razona sobre 7 días, y es un proyecto comunitario que envuelve otras
fuentes: cambiar una dependencia frágil por otra frágil no es resiliencia.

### Lo que se pierde, dicho sin rodeos

met.no **no publica probabilidad de precipitación**, así que en el camino de respaldo `prob_lluvia`
viene en `None`. **No apaga ninguna regla:**

- **C1** (≥5 mm **o** prob ≥60 % **o** condición lluviosa) → sigue disparando por mm y condición
- **C2** (1–4,9 mm **o** prob 30–59 %) → sigue disparando por mm
- **C6** (viento ≥40 km/h) → intacta

La propuesta §3.5 ya contemplaba este caso: *"las reglas usan `precip_mm` y `weather_code`"*.

### Cómo se mantiene el vocabulario

Los `symbol_code` de met.no se traducen a **códigos WMO**, así que el texto de la condición sale
del mismo diccionario de siempre. La regla C1, que busca «lluvia/chubasco/tormenta» en ese texto,
sigue funcionando **sin tocar nada aguas abajo**.

## Consecuencias

- ✅ La cadena de degradación ahora **cruza proveedores**, que es lo que la hace real. Antes el MCP
  propio y el respaldo eran la misma fuente (debilidad anotada en el ADR-0002).
- ✅ Un **punto único** para el clima: cinco llamadas dispersas pasaron a una, y la fuente usada
  queda registrada.
- ➕ Sin dependencias nuevas: `urllib` de la biblioteca estándar.
- ➖ Una fuente externa más que vigilar, y un mapeo de símbolos que mantener si met.no lo amplía.
- ⚠️ **Condición de uso:** met.no **exige** un `User-Agent` identificatorio con contacto y bloquea
  los genéricos (`METNO_USER_AGENT`). Hay un test que lo fija para que nadie lo quite por error.

## Lo que costó encontrar

met.no entrega puntos **horarios** que llevan `next_1_hours` **y** `next_6_hours` a la vez durante
unos 2,5 días. Sumar el de 6 h en cada punto contaba la misma ventana **seis veces**: se vieron
**101 mm** donde había ~17.

Es un fallo **invisible**: no lanza, no rompe ningún test genérico, y habría inflado la lluvia lo
bastante como para disparar **C1 (carpa obligatoria)** en días secos — es decir, habría cambiado
cotizaciones reales. Solo aparece si uno se pregunta si la cifra es **plausible**.

Corregido y fijado con un test de regresión.

## Cuándo revisar esta decisión

- Si met.no empieza a publicar probabilidad de precipitación: se podrían igualar los dos caminos.
- Si Open-Meteo deja de sobrecargarse de forma sostenida: el orden sigue siendo correcto igual.
