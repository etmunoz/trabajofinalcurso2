<!--encabezado-grupo-->
> **Archivo:** `respuestas/0025-coherencia-documental.md`  
> **Objetivo:** Resultado del barrido documental y de las instrucciones de evidencia de voz.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261201 · **Última modificación:** 20261201
<!--/encabezado-grupo-->

# Salida 0025 — Coherencia documental: qué está operativo, dicho en cada documento

## 1 · Primero se comprobó, después se escribió

El pedido era documental, pero la parte difícil no era escribir: era **tener derecho a escribir
«operativo»**. Así que antes de tocar un solo documento se llamó al sistema en producción, con el
**entorno del propio servicio** (variables leídas de `/proc/<pid de tfc2-langgraph>/environ`, no de
un `.env` de prueba), y solo de lectura: nada de crear cotizaciones.

```
[OK] RAG documental (Redis+RediSearch) .. cita condiciones_contrato.md: 80 % del anticipo
[OK] GraphRAG ......................... devuelve el RECORRIDO: "chilena ←ES_DE– Ajiaco"
[OK] Clima Chile por A2A .............. Pirque → 17,3–27,3 °C, fuente "agente meteorologia vía A2A"
[OK] Clima Mendoza por MCP ............ delegacion MCP, por el SERVIDOR PROPIO
[OK] PostgreSQL / almacen ............. localhost:5432/tfc2, 2 destinatarios en allowlist
[OK] Correo configurado ............... SMTP_USER y SMTP_PASS presentes
```

Evidencia: [`../evidencias/entrega/estado_operativo_20261201.txt`](../evidencias/entrega/estado_operativo_20261201.txt).

## 2 · El hallazgo que más cambia la entrega

**El camino MCP estaba operativo y el repositorio lo declaraba como «sin evidencia propia».**

`evidencias/entrega/09_mcp/EVIDENCIAS.md` decía, textual: *"⚠️ Sin evidencia propia todavía. La
clave de Meteosource está revocada y Open-Meteo devolvió 503"*. Eso era cierto **ayer**. Hoy
Open-Meteo se recuperó, el servidor MCP propio está en servicio, y Mendoza se resuelve por MCP con
datos reales:

```
delegacion : MCP
fuente     : Open-Meteo vía MCP propio (respaldo del MCP externo)
datos      : 20,7/12,0 °C · 0 mm · viento 8,5 km/h · Nublado
traza      : search_places → Error: Meteosource does not know this API key (mistyped or revoked)
             | pronostico_diario(Mendoza) → {"lugar": {"nombre": "Mendoza", …
```

Esa traza es **mejor evidencia que la original**: no muestra un camino feliz, muestra el sistema
**resistiendo el fallo real de un tercero** sin cambiar de protocolo. La ampliación de MCP pasó de
❌ a ✅ en la tabla por criterio, con su archivo propio
([`09_mcp/01-mcp-propio-en-vivo.txt`](../evidencias/entrega/09_mcp/01-mcp-propio-en-vivo.txt)).

**Meteosource sigue rechazando su clave, y no se arregló.** El token configurado en la VPS es
literalmente el texto de ejemplo `pega-tu-api-key-de-meteosource`. Se dejó dicho en los documentos
en vez de disimularlo: es el escenario que motivó el ADR-0002.

## 3 · El sesgo que tenía el repositorio

El PM pidió que ningún documento se leyera como «funcional sin operar». Al barrer apareció que el
sesgo iba **sobre todo al revés**: documentos escritos antes del despliegue que seguían diciendo
que faltaba. Un auditor leyendo eso concluiría que el trabajo está a medias.

| Documento | Decía | Es |
|---|---|---|
| `ARQUITECTURA.txt` | *"agente_catering está PLANIFICADO (aún no existe)"* | operativo desde el 2026-11-30 |
| `LEAME.txt` | *"POR CONSTRUIR (Hitos 3-7)… están PLANIFICADOS"* | los cinco hitos desplegados |
| `reglas_desarrollo.md` | `src/agente_catering/` **🚧 PLANIFICADO** · *"(planificado) ajustes por clima"* | operativo; C1–C8 activas |
| `ROADMAP.md` | *"Hitos 0–7 ✅ en código · **falta deploy + QA en vivo**"* | mergeado, desplegado y verificado |
| `especificacion.md` | *"◐ falta verificarlo en vivo"* en 53 filas | la QA en vivo ocurrió el 2026-11-30 |
| `README.md` | *"⏳ falta desplegarlo / falta verificarlo en vivo"* | hitos 6, 7 y 8 cerrados |
| `MEJORAS_FUTURAS.md` | *"◐ implementadas, falta verlas en vivo"* | las cinco ampliaciones operativas |
| `09_mcp/EVIDENCIAS.md` | *"⚠️ Sin evidencia propia todavía"* | ✅ con evidencia propia |
| `adopcion_ingenieria.md` | *"sin CI configurado"*, *"roles planificados"*, *"especificación pendiente"* | CI, roles y especificación existen |

**Cifras de la suite**, que estaban en cuatro valores distintos según el documento (239, 241, 191,
264) y ninguno era el de hoy: **310 passed, 10 skipped**.

## 4 · Lo que NO se reescribió, y por qué

Esta es la parte que importa más que las correcciones, porque es donde era fácil hacer daño.

**Los documentos fechados se dejaron intactos.** La bitácora, `docs/revisiones/`, los volcados de
`docs/referencias/` y la tabla de brecha de `adopcion_ingenieria.md` son **registros de lo que se
midió cuando se midió**. Corregirlos hacia atrás los convertiría en ficción cómoda. A cada uno se
le agregó un **puntero fechado** a dónde se cerró la cosa, con la etiqueta explícita: *"esta tabla
es la FOTO del 2026-11-28 17:30, no el estado de hoy"*.

**Las 53 marcas `◐` de la especificación no se voltearon una por una.** Habría sido un clic y una
mentira a escala: afirmar verificación fila por fila que no se hizo fila por fila. En su lugar va
un banner fechado arriba del documento que dice **qué** se verificó (los 6 criterios con
`qa_entrega.py`, 23 casos adversos con `qa_adversa.py`, y capacidad por capacidad hoy), **con qué**
y **qué no**. La leyenda de estados ahora explica por qué las marcas quedan como quedaron.

**`docs/PROPUESTA.txt` no se tocó.** Es el diseño acordado con el grupo y entregado; no es un
documento de estado.

## 5 · Lo que falta, dicho en todos los documentos que corresponde

**El canal de voz.** Está desplegado y servido en `sabores.etmk.cl/voz`, y **no tiene evidencia
grabada**. No se puede generar por software: necesita a una persona hablándole al micrófono. Quedó
dicho con esas palabras en el README, `LEAME.txt`, `ARQUITECTURA.txt`, `docs/ARQUITECTURA.md`,
`ROADMAP.md`, `PLAN.md`, la especificación, el guion de demo y la tabla por criterio.

Se escribió [`docs/EVIDENCIA-DE-VOZ.md`](../docs/EVIDENCIA-DE-VOZ.md) con el paso a paso para
**Mac, Windows y Linux**. Las dos cosas que arruinan la toma, por delante de todo lo demás:

1. **Firefox no sirve** — no implementa `SpeechRecognition`; el botón queda deshabilitado. Va
   Chrome.
2. **Sin audífonos** — la grabación de pantalla captura el micrófono, no el audio del sistema. Con
   audífonos queda la pregunta y **silencio** donde el sistema contesta.

Y el detalle que más tomas arruina en Mac: en ⌘+Shift+5 el micrófono viene en **Ninguno** por
defecto. Graba la imagen y nada de audio.

## 6 · Nivel de estado (reglas §7)

**3/3** en lo documental: cada afirmación de «operativo» se respalda con una llamada real al
sistema, y los enlaces relativos de los 18 archivos tocados se verificaron **uno por uno** (0
rotos). Suite: **310 passed, 10 skipped**.

**Pendiente declarado, no resuelto:** **63 archivos** siguen sin los 6 campos del encabezado §4.1.
Se completaron los de los documentos editados acá; el resto **no** se tocó porque
`tools/aplicar_encabezados.py` sin `--check` reescribe también la bitácora —ya pasó una vez, 118
archivos— y eso merece un PR propio con el alcance acotado.
