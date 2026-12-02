<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0039-canal-de-voz.md`  
> **Objetivo:** Prompt de la revisión de las grabaciones de voz y de los arreglos que destaparon.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Prompt 0039 — Revisar la evidencia de voz y arreglar lo que muestre

**Pedido del PM (2026-12-02), en tres tiempos:**

1. *"crea una herramienta para transcribir el video, y lees la transcripción."* — y, sobre qué
   motor usar: *"elije lo que más te convenga para cumplir con el objetivo. lo que sea de mejor
   calidad para no perder nada."*
2. *"si saca fotogramas de muestra para dejarlos en la evidencia."*
3. *"sí, arma el PR con los cuatro arreglos y enlaza la evidencia"*

Gustavo Reyes había grabado cuatro sesiones hablándole al sistema en producción. El encargo no era
solo archivarlas: era **mirarlas de verdad** y decir qué muestran.

## Lo que había que decidir

**Con qué transcribir.** El reconocedor de macOS (`SFSpeechRecognizer`) informa
`supportsOnDeviceRecognition = False` para `es-CL`, así que usarlo habría **mandado el audio de
nuestro grupo a servidores de Apple**. Se descartó por eso, no por calidad. Quedó Whisper local.

**Qué mirar en los fotogramas.** El PM pidió muestras para la evidencia; antes de elegirlas había
que barrer los videos buscando credenciales a la vista, porque una grabación de pantalla las
muestra sin que nadie lo note.

## Qué se esperaba y qué pasó

Se esperaba archivar evidencia de algo que ya funcionaba. Lo que apareció fueron **cuatro defectos
que ninguna prueba automática podía ver**: tres porque son de lo que el usuario *oye*, y el cuarto
porque solo se manifiesta cuando alguien **dicta sin puntuación** — que es exactamente lo que pasa
cuando se habla en vez de escribir.

El detalle está en [`respuestas/0039-canal-de-voz.md`](../respuestas/0039-canal-de-voz.md) y la
evidencia en [`evidencias/0039-canal-de-voz/`](../evidencias/0039-canal-de-voz/EVIDENCIAS.md).
