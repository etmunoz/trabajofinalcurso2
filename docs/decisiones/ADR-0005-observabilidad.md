<!--encabezado-grupo-->
> **Archivo:** `docs/decisiones/ADR-0005-observabilidad.md`  
> **Objetivo:** Decisión de arquitectura — observabilidad y trazabilidad del agente.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# ADR-0005 · Observabilidad: traza por paso, salud externa y auditoría

- **Estado:** ACEPTADA (2026-12-02), a pedido del PM, en cinco fases.

## Contexto

La tabla `ejecuciones` deja una fila por petición con su ruta y su **duración total**. Alcanza para
demostrar que el flujo corrió —criterio de la pauta— pero no para entenderlo. Tres preguntas del
PM no tenían respuesta:

| Pregunta | Por qué no se podía responder |
|---|---|
| *¿qué está lento?* | solo existía el total: 9 s, sin saber de qué |
| *¿qué se cae dentro?* | `fallos` vivía en el estado del grafo y **nunca se guardaba** |
| *¿en qué parte se pega?* | la fila se escribía en un nodo del **final**: una excepción en medio no dejaba **ninguna** fila |

Ese último es el que ordenó todo: **la traza existía solo si la petición terminaba bien**, o sea
que justo las ejecuciones que hay que investigar eran las que no dejaban rastro.

## Decisión

Cuatro tablas en `src/observabilidad/traza.py`, y un visor en el monitor.

| Tabla | Una fila por | Se poda |
|---|---|---|
| `ejecuciones` (existente, + 3 columnas) | petición, **abierta al empezar** | no |
| `pasos` | nodo o herramienta, con **sus** ms | sí |
| `externos` | llamada a un tercero | sí |
| `auditoria` | acción que **cambia datos**, con quién | **no** |

**Principios que la gobiernan:**

1. **La traza observa, no decide.** Ninguna función lanza; `externo()` anota el fallo y **vuelve a
   lanzar**, para que el sistema siga degradando (met.no, réplica local, C7). Un sistema de
   observabilidad que tumba lo observado es peor que no tenerlo.
2. **Se instrumenta en los puntos únicos que ya existen**, no en cada sitio de llamada:
   `fuentes.pronostico()` cubre todo el clima (ADR-0003) y `clima.consultar_clima()` cubre A2A y
   los dos MCP (ADR-0002). El bucle que registra los nodos del grafo los envuelve a los doce.
3. **Un 200 inútil es un error.** Open-Meteo respondiendo sin días no lanza, y para el sistema es
   una caída: contarlo como éxito diría 0 % de error mientras nadie recibe pronóstico.
4. **Nunca se guarda un secreto.** La auditoría dice que alguien cambió una clave, no cuál.
5. **El detalle se poda; la responsabilidad no.** `pasos` y `externos` caducan —el paso a paso de
   hace un mes ya no sirve para mejorar nada—; `auditoria` y `ejecuciones` se quedan.

**Claves naturales y portabilidad.** `pasos` usa `(id_ejecucion, orden)` y las otras un `uuid`
en `TEXT`: `SERIAL` y `AUTOINCREMENT` se escriben distinto en PostgreSQL y SQLite, y todo esto
tiene que funcionar igual en los dos (reglas §3.1). Los percentiles se calculan en Python por lo
mismo.

**El enlace entre una ejecución y sus llamadas externas va por `ContextVar`.** `fuentes.py`,
`correo.py` y `rag.py` están a varias capas del gateway: pasarles el id por parámetro obligaba a
cambiar firmas en media aplicación por un dato de diagnóstico. Si el contexto falta, la fila se
guarda igual — se pierde el enlace, no el dato.

## Consecuencias

**A favor**

- Se puede abrir **una** ejecución y ver su línea de tiempo: qué nodo, qué herramienta, cuántos ms
  y en qué paso se cortó.
- `lentitud()` da p50/p95 por paso. El **p95** es la cifra que importa: el promedio esconde la
  llamada de 9 s entre nueve de 400 ms.
- La salud externa tiene **historia**, así que *"¿somos nosotros o es el tercero?"* se contesta con
  datos y no con impresiones.
- Las acciones del monitor y de la administración quedan a nombre de alguien, **incluidos los
  intentos rechazados**.
- El visor es de **lectura**, así que un `lector` (ADR-0004) lo recorre completo: investigar una
  ejecución es justo lo que un revisor necesita.
- **El monitor quedó siendo solo observación** (2026-12-02): sus dos acciones —aprobar un pedido y
  escribir secretos— se mudaron a la administración. Antes la frase *"el monitor observa"* era una
  intención; ahora es cierta, y por eso el permiso de **ver** y el de **cambiar** dejaron de
  mezclarse en un mismo sitio.

**En contra, y hay que decirlo**

- **Cada paso es un INSERT.** Con el volumen de este proyecto es despreciable frente a una llamada
  de red, pero **no está medido**. Si el tráfico creciera, lo primero a mirar es escribir los pasos
  en lote al cerrar la ejecución, en vez de uno por uno.
- **La tabla `pasos` crece rápido**: ~10 filas por petición. De ahí la poda, que **hay que correr**
  —hoy es manual (`traza.podar()`), no hay tarea programada—.
- **La regla «nunca lanzar» esconde los errores propios.** Un bug de la traza se traga a sí mismo:
  ya pasó con el contador de pasos, que perdía los dos últimos **en silencio**. El contrapeso son
  las pruebas de integración, que miran el resultado y no el proceso.
- **La auditoría no es inviolable.** Un `admin` puede borrar filas por SQL; esto deja rastro de uso
  normal, no una cadena de custodia.
