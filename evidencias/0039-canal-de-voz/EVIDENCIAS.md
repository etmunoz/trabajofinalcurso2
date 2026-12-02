<!--encabezado-grupo-->
> **Archivo:** `evidencias/0039-canal-de-voz/EVIDENCIAS.md`  
> **Objetivo:** Canal de voz probado de punta a punta — fotogramas, transcripciones y lo que revelan.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Canal de voz — cuatro grabaciones en `sabores.etmk.cl/voz`

Gustavo Reyes grabó cuatro sesiones el **2026-12-02, entre 00:05 y 00:34**, hablándole al sistema
en producción. Cubren **REQ-ALC-03** (canal de voz) y, de paso, dan evidencia visual de ReAct, A2A,
RAG y los guardrails.

Los videos **no están en el repositorio**: pesan 92 MB y `.gitignore` excluye `work/` y `*.mov`. Acá
queda lo citable — el fotograma y el texto—; los originales los tiene el PM.

## Fotogramas

Recortados a **barra de dirección + página**. Se quitó el resto de la pantalla a propósito: eran el
escritorio y los marcadores personales de quien grabó, que no son parte de la entrega.

| Archivo | Qué prueba |
|---|---|
| [`01-fuera-de-alcance.jpg`](fotogramas/01-fuera-de-alcance.jpg) | Consulta fuera de alcance rechazada citando **L4/L10**. Ruta `router:fuera_alcance → respuesta_limite`. |
| [`02-consulta-rag-receta.jpg`](fotogramas/02-consulta-rag-receta.jpg) | **RAG**: receta recuperada con su fuente (`china-pollo-con-verduras-al-wok.md`). Ruta `router:consultar → herramienta:buscar_documentos → parada_P1`. |
| [`03-falta-un-dato.jpg`](fotogramas/03-falta-un-dato.jpg) | Falta la cantidad de personas y el agente **la pide** en vez de inventarla: `pedir_dato`. |
| [`04-cotizacion-dictada.jpg`](fotogramas/04-cotizacion-dictada.jpg) | El dictado entra al campo y sale una cotización completa. |
| [`05-ruta-react-completa.jpg`](fotogramas/05-ruta-react-completa.jpg) | **La mejor de las cinco**: ReAct de 6 pasos con 5 herramientas, parada **P1**, **A2A** al especialista de clima, regla **C3** aplicada, guardias de entrada y salida. |

La ruta completa que se lee en el último:

```
guardia_entrada → router:cotizar → extraer_datos → validar_limites:ok → react:paso1 →
herramienta:verificar_restricciones → react:paso2 → herramienta:costear_menu → react:paso3 →
herramienta:consultar_clima_evento → react:paso4 → herramienta:aplicar_reglas_clima →
react:paso5 → herramienta:calcular_logistica → react:paso6:parada_P1 → armar_cotizacion →
registrar_ejecucion → guardia_salida · agente_catering
```

## Transcripciones

En [`transcripciones/`](transcripciones/), generadas con
[`tools/transcribir_video.py`](../../tools/transcribir_video.py) (Whisper `medium`, **local**: el
audio no salió del equipo).

Son salida de máquina y se dejan **sin corregir**. Dos cosas que no hay que leer al pie de la letra:

- En `Prueba_03` la transcripción dice *«necesito cuatro personas»*; el fotograma muestra el texto
  real, *«Para cotizar necesito: cuántas personas.»*. **Manda el fotograma.**
- El *«¡Gracias por ver el vídeo!»* del final de `Prueba_03` **no está en la grabación**: es una
  alucinación de Whisper sobre el silencio final.

## Lo que las grabaciones destaparon

Cuatro defectos reales, todos visibles o audibles ante el docente. Ninguno estaba detectado antes.

1. **El Markdown se muestra y se lee crudo.** La página `/voz` escribe la respuesta con
   `textContent` y se la pasa igual al sintetizador, así que en pantalla se lee `**Cocina:**` y
   `### Ingredientes`, y la voz dice *«asterisco asterisco cocina dos puntos»*. Buena parte de los
   102 segundos de `Prueba_02` es la voz recitando signos de puntuación.
   → [`src/canales/web.py`](../../src/canales/web.py) (`hablar()` y `resp.textContent`).
2. **El `$` se pronuncia «dólares».** Los montos se arman con `"$" + …` y la voz es-CL lo lee como
   dólares: el total se escucha como *«un millón doscientos trece mil novecientos dólares»*. Una
   cotización chilena narrada en dólares es un error de contenido.
   → [`src/agente_catering/graph.py`](../../src/agente_catering/graph.py) `_money()`.
3. **El id de ejecución se lee en voz alta, dígito por dígito.** Se agrega a toda respuesta; en
   `Prueba_04` son los últimos ~11 segundos recitando hexadecimal. En pantalla sirve para
   trazabilidad; hablado, no.
   → [`src/agente_catering/graph.py`](../../src/agente_catering/graph.py), armado de la respuesta final.
4. **La comuna quedó como «Pirque Y».** Se dictó *«en la comuna de pirque y al aire libre»* y el
   extractor se tragó la conjunción dentro del nombre. Se ve en
   [`04-cotizacion-dictada.jpg`](fotogramas/04-cotizacion-dictada.jpg) y
   [`05-ruta-react-completa.jpg`](fotogramas/05-ruta-react-completa.jpg).

Y una clasificación equivocada que **no** cambió el desenlace: en `Prueba_03` el router marcó
`modificar` donde correspondía `cotizar`. Igual llegó a `pedir_dato`, que es lo correcto, pero la
intención quedó mal registrada.

## Revisión de seguridad de las grabaciones

Se muestrearon **76 fotogramas** (uno cada 4 s en los cuatro videos) y se redujeron a **10 estados
distintos** por diferencia de imagen; los 10 se revisaron uno por uno.

- **Sin credenciales, claves, tokens ni API keys** en ninguno.
- La URL es siempre `sabores.etmk.cl/voz`, sin parámetros ni token.
- Lo que **sí** aparecía, y por eso los fotogramas van recortados: la pestaña del correo personal de
  quien grabó, su barra de marcadores y su escritorio. No es una filtración de credenciales, pero no
  tiene por qué viajar en la entrega.

> Para la próxima tanda: grabar con la ventana del navegador sola (o una ventana nueva sin
> marcadores) evita todo este recorte.

## Una grabación venía mal nombrada

La tercera llegó como `Prueba_03_CotizacionFallida` y **no es una falla**: faltaba la cantidad de
personas y el agente la pidió (`pedir_dato`), que es exactamente el comportamiento correcto. Se
renombró a **`Prueba_03_FaltaUnDato`**, que es lo que muestra.

Queda anotado porque el riesgo era real: un auditor lee «fallida» en el nombre de un archivo y
asume defecto sin abrirlo. **Una evidencia mal nombrada argumenta en contra de uno mismo.**
