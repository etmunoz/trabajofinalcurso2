<!--encabezado-grupo-->
> **Archivo:** `respuestas/0039-canal-de-voz.md`  
> **Objetivo:** Qué mostraron las grabaciones de voz, qué se arregló y qué quedó aprendido.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Respuesta 0039 — La evidencia que nadie había mirado

## Resumen

Cuatro grabaciones del canal de voz, hechas para **cumplir** un requisito propio (`REQ-ALC-03`),
terminaron encontrando **cuatro defectos** en producción. Ninguno aparecía en las 444 pruebas que
había: tres son de lo que el usuario **oye** y el cuarto solo se dispara al **dictar sin
puntuación**.

## La herramienta de transcripción

[`tools/transcribir_video.py`](../tools/transcribir_video.py). Corre **en el equipo**: el audio no
sale. Dos decisiones que costaron y conviene no repetir desde cero:

- **No se usó el reconocedor de macOS.** `SFSpeechRecognizer` informa
  `supportsOnDeviceRecognition = False` para `es-CL` («Required assets are not available»), así que
  habría enviado las grabaciones a Apple.
- **No se usó el lector de video de `faster-whisper`.** Con PyAV 19 esa ruta está rota: la
  biblioteca llama a `av.open(..., metadata_errors=...)` y ese argumento ya no existe. En vez de
  fijar una versión vieja de PyAV —que le hereda el problema a quien instale esto mañana—, el audio
  se extrae con `afconvert`, que viene con macOS (este Mac **no tiene** ffmpeg), y a Whisper se le
  entregan las muestras.

### Lo que casi se pierde

Con los **valores por omisión** de Whisper, la respuesta hablada del sistema **desaparecía entera**.
En `Prueba_03` había 14 segundos con la misma energía que la voz humana y la transcripción devolvía
cero: el detector de voz (VAD) toma la voz sintética por silencio, y los umbrales de descarte la
tiran por «poco probable».

Es decir: la primera transcripción decía que el sistema **no contestaba**, y era mentira. Para una
evidencia hay que **transcribir de más y filtrar después**, nunca al revés. Los cuatro ajustes y el
porqué quedaron escritos en la herramienta.

## Los cuatro defectos

| # | Qué | Dónde | Cómo se vio |
|---|---|---|---|
| 1 | El Markdown se **muestra y se lee** crudo | `src/canales/web.py` | la voz decía «asterisco asterisco cocina dos puntos»; en pantalla se leía `**Cocina:**` |
| 2 | El `$` se pronuncia **«dólares»** | `src/canales/web.py` | el total sonó «un millón doscientos trece mil novecientos **dólares**» |
| 3 | El **id de ejecución** se recita dígito por dígito | `src/canales/web.py` | once segundos de hexadecimal al final de `Prueba_04` |
| 4 | La comuna quedó **«Pirque Y»** | `src/agente_catering/extraccion.py` | impreso en la cotización N° 28 |

Los tres primeros son el mismo error de fondo: **se asumió que el texto que se muestra sirve igual
para decirse**. No sirve. Ahora hay dos funciones separadas, `aTextoPlano()` y `paraVoz()`, y una
sola copia compartida por las dos páginas para que no vuelvan a divergir.

El cuarto es más interesante. `_lugar_desconocido()` captura hasta **dos palabras** tras «en …», y
la segunda se comió la conjunción: *«en la comuna de pirque **y** al aire libre»* → lugar
`pirque y`. Con **coma** siempre funcionó —por eso ninguna prueba lo vio: todas las pruebas estaban
escritas, y **quien escribe pone comas; quien dicta, no**.

## Lo que no era un defecto

- **La tercera grabación no era una falla, pese a su nombre.** Llegó como
  `Prueba_03_CotizacionFallida`; faltaba la cantidad de personas y el agente la pidió
  (`pedir_dato`), que es el comportamiento correcto. Se renombró a `Prueba_03_FaltaUnDato`: un
  auditor lee «fallida» y asume defecto sin abrir el archivo.
- El router sí clasificó `modificar` donde correspondía `cotizar`, pero **el desenlace fue el
  correcto igual**. Queda anotado en `docs/MEJORAS_FUTURAS.md`, no se tocó acá.

## Revisión de seguridad de las grabaciones

76 fotogramas muestreados (uno cada 4 s), reducidos por diferencia de imagen a **10 estados
distintos**, revisados uno por uno. **Sin credenciales, claves ni tokens.** La URL es siempre
`sabores.etmk.cl/voz`, sin parámetros.

Sí aparecían el correo personal de quien grabó, su barra de marcadores y su escritorio. Por eso los
fotogramas de la evidencia van **recortados a barra de dirección + página**. Para la próxima:
grabar con una ventana limpia.

## Cómo se probó

El arreglo de voz vive en el navegador, así que la prueba **ejecuta el JavaScript de verdad con
node** ([`tests/test_texto_hablado.py`](../tests/test_texto_hablado.py)) en vez de revisar que el
archivo contenga cierto texto. Importaba: el defecto original era justamente que la función **no
existía** y nadie lo notó.

Esa prueba encontró dos errores en el propio arreglo antes de que saliera: el regex del monto se
llevaba la coma siguiente (`$250.000, C3` → «250.000, pesos C3») y la viñeta inicial se leía como
«coma».

**462 passed, 10 skipped** (`env -u PG_DSN uv run pytest -q`).

## De yapa

`tools/aplicar_encabezados.py --check` reclamaba por archivos de `work/`, que `.gitignore` excluye:
recorría el disco sin preguntarle a git. Ahora enumera con `git ls-files --cached --others
--exclude-standard`. Lo rompió este mismo PR al crear `work/`, así que se arregla acá.

## Lo que queda aprendido

**Una evidencia que no se mira no es una evidencia.** Las grabaciones llevaban horas archivadas y
«demostraban» que el canal funcionaba. Mirarlas de verdad encontró cuatro defectos, y uno de ellos
—la comuna— salía **impreso en la cotización** que el docente iba a ver.

Y el corolario: **las pruebas escritas prueban el uso escrito**. El canal de voz tiene usuarios que
dictan, y dictar no es escribir. Ninguna de las 444 pruebas ponía una frase sin comas.
