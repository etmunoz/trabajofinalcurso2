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

## Cierre: merge, despliegue y puesta en servicio

Todo el mismo día, 2026-12-02. Evidencia capturada ejecutando los comandos, no transcrita:
[`evidencias/0039-canal-de-voz/01-puesta-en-servicio.txt`](../evidencias/0039-canal-de-voz/01-puesta-en-servicio.txt).

| Paso | Resultado |
|---|---|
| PR #24 mergeado | `75909e0` en `main`, CI verde (462 passed) |
| Código en la VPS | los **2** módulos tocados con el **mismo md5** que `main` |
| Servicios | `tfc2-web` y `tfc2-api` reiniciados 20:07:50 UTC; `tfc2-langgraph` **intacto**, no lo necesitaba |
| Las dos páginas | definen `paraVoz()` y hablan por ella; la caja de `/voz` muestra texto plano |
| La comuna | `pirque` (no `pirque y`), y `puerto montt` sigue entero |

**Nivel de estado (§7 de las reglas): 3/3, también en servicio.**

### Lo que no se pudo verificar por HTTP

Pedir `https://sabores.etmk.cl/voz` con sesión iniciada como `vendedor` redirige a «Cambiar
clave»: esa cuenta tiene el estreno obligatorio, que es el comportamiento diseñado. **No se cambió
la clave**, porque es la credencial inicial documentada en el `.env` y cambiarla la invalidaría.

La verificación se hizo entonces contra el **código que los servicios tienen cargado**, que es el
mismo que sirven: los procesos reiniciaron **después** del rsync y Python construye
`PAGINA`/`PAGINA_VOZ` al importar el módulo.

> **Para la demo:** el docente se va a topar con esa pantalla en su primer ingreso. Si no se
> quiere esa fricción delante de él, hay que estrenar la clave antes.

### Dos trampas que el despliegue destapó

Ninguna era del PR; las dos aparecieron **por** desplegarlo.

**El rsync habría subido los videos a producción.** `deploy_local_a_vps.sh` copiaba todo lo no
excluido, y `work/` no estaba excluido: una pasada en seco mostró **184 MB de video** camino al
servidor. Se arregló antes de desplegar (`7246194`). Es el mismo descuido que en `.gitignore`:
apareció una carpeta de material en bruto y **ni git ni rsync sabían que no debían tocarla**.

**El comando de reinicio que se dio estaba mal.** Se ofreció
`ssh etmkuseretmk2@etmk.cl 'sudo systemctl restart …'`, y ese usuario entra como **`web6`**, que no
está en sudoers: `Sorry, user web6 may not run sudo on server28`. No era falta de terminal ni de
clave — ese error no se parece al que uno espera, y manda a perseguir la pista equivocada. Son
**dos accesos distintos**: `etmkuseretmk2` sube código, `administrator` reinicia. Quedó escrito
como paso 0 de la guía (`134e827`), que documentaba los reinicios pero no con qué acceso se hacen.

## Lo que queda aprendido

**Una evidencia que no se mira no es una evidencia.** Las grabaciones llevaban horas archivadas y
«demostraban» que el canal funcionaba. Mirarlas de verdad encontró cuatro defectos, y uno de ellos
—la comuna— salía **impreso en la cotización** que el docente iba a ver.

Y el corolario: **las pruebas escritas prueban el uso escrito**. El canal de voz tiene usuarios que
dictan, y dictar no es escribir. Ninguna de las 444 pruebas ponía una frase sin comas.

Lo tercero salió del despliegue: **apareció una clase de archivo nueva —material en bruto, pesado,
que no se entrega— y hubo que enseñarle a tres herramientas distintas a ignorarla**: `.gitignore`,
el rsync del despliegue y el verificador de encabezados. Las tres fallaron igual y por separado,
cada una descubierta por el paso siguiente. Cuando entra al repositorio algo de una naturaleza que
antes no existía, conviene recorrer de una vez todo lo que camina el árbol de archivos, en vez de
esperar a que cada herramienta avise a su turno.
