<!--encabezado-grupo-->
> **Archivo:** `docs/EVIDENCIA-DE-VOZ.md`  
> **Objetivo:** Instrucciones para grabar la evidencia del canal de voz, paso a paso y por sistema operativo.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261201 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Cómo grabar la evidencia del canal de voz

> **Ya está hecha.** Gustavo Reyes grabó cuatro sesiones el 2026-12-02; los fotogramas y las
> transcripciones están en
> [`evidencias/0039-canal-de-voz/`](../evidencias/0039-canal-de-voz/EVIDENCIAS.md). Estas
> instrucciones se quedan acá porque sirven para **repetir** la grabación —si hay que rehacerla
> después de los arreglos, o si otro integrante quiere grabar la suya.

> **Antes que nada: esto NO lo pide la pauta.** Verificado contra
> `docs/Pauta_tarea_final_Curso_2.pdf` el 2026-12-02 — las palabras «voz», «audio», «grabación» y
> «micrófono» no aparecen ni una vez. La exigencia sale de **nuestra propia propuesta**
> (`REQ-ALC-03`). Si la grabación no sale, **no cuesta nota**.
>
> Valió hacerla igual, y por una razón que no esperábamos: las cuatro grabaciones destaparon
> **cuatro defectos** que ninguna prueba automática veía. Háganla sin apuro y sin angustia.

**Por qué hace falta una persona.** Todo lo demás se puede comprobar ejecutando código. Esto no: el
canal de voz usa el **micrófono y los parlantes del navegador**, así que la única evidencia posible
es alguien hablándole al sistema y el sistema contestándole en voz alta.

**Lo tiene que hacer una sola persona del grupo.** No hace falta que graben los tres.

---

## Antes de empezar: dos cosas que suelen arruinar la toma

**1 · El navegador.** La página usa la **Web Speech API** del navegador (`SpeechRecognition` para
el dictado y `speechSynthesis` para la respuesta hablada).

| Navegador | Sirve |
|---|---|
| **Chrome** | ✅ Sí — es el recomendado, en los tres sistemas |
| **Edge** | ✅ Sí |
| **Safari** (Mac) | ✅ Sí (14.1 o superior) |
| **Firefox** | ❌ **No.** No implementa `SpeechRecognition`: el botón del micrófono aparece deshabilitado y la página te avisa *"tu navegador no soporta dictado por voz"* |

Si grabás en Firefox vas a grabar la pantalla de error, no la funcionalidad. **Usá Chrome.**

**2 · No uses audífonos.** Parece un detalle y es el que más tomas arruina.

La grabación de pantalla captura **tu micrófono**, pero en Mac y en Linux **no captura el audio
del sistema** sin instalar software extra. Si escuchás la respuesta por audífonos, el video va a
tener tu voz preguntando y **silencio** donde el sistema contesta — justo la mitad que hay que
demostrar.

**La solución es simple: dejá que suene por los parlantes del equipo.** El micrófono recoge la voz
del sistema y queda todo en la misma pista. Grabá en una habitación silenciosa y con el volumen
alto, pero no tanto que sature.

---

## Paso 1 · Entrar al sitio

1. Abrí **Chrome** en `https://sabores.etmk.cl`
2. Iniciá sesión con tu usuario. **Si no tenés uno, pedíselo a Ezequiel** — los crea en
   `/usuarios` y te pasa una clave temporal por un canal aparte (no por el grupo de chat).
3. La **primera vez el sistema te obliga a cambiar la clave**. Hacelo antes de empezar a grabar,
   así no queda tu clave en el video.
4. Entrá a **`https://sabores.etmk.cl/voz`** (o hacé clic en el enlace de voz desde el chat).

> ⚠️ **Importante:** cambiá la clave **antes** de poner a grabar. Si la cambiás con la grabación
> andando, tu clave queda escrita en el video y hay que empezar de nuevo.

## Paso 2 · Permitir el micrófono

Al apretar el botón del micrófono 🎤 por primera vez, Chrome pregunta si permitís el acceso.
Dale **Permitir**. Si por error le diste "Bloquear", está en el **candado 🔒 de la barra de
direcciones → Configuración del sitio → Micrófono → Permitir**, y después recargá la página.

**Probá una vez sin grabar**, para confirmar que el dictado escribe lo que decís y que la
respuesta suena por los parlantes. Recién después ponés a grabar.

---

## Paso 3 · Poner a grabar la pantalla *con* el micrófono

### 🍎 En un Mac

1. Apretá **⌘ + Shift + 5** (aparece la barra de captura).
2. Elegí **Grabar pantalla completa** (el ícono de pantalla con un círculo).
3. **Abrí `Opciones` y en `Micrófono` elegí el micrófono del Mac** — por defecto viene en
   *Ninguno* y **esa es la causa número uno de videos muertos**: graba la imagen y nada de audio.
4. Clic en **Grabar**.
5. Para terminar: el **ícono ⏹ de la barra de menú**, arriba a la derecha (o ⌘ + Control + Esc).
6. El video queda en el **Escritorio** como `.mov`.

*Alternativa:* **QuickTime Player → Archivo → Nueva grabación de pantalla**, y en la flecha ⌄ al
lado del botón de grabar elegís el micrófono. Es lo mismo con más clics.

### 🪟 En Windows

1. Abrí Chrome en la página de voz.
2. Apretá **⊞ Win + Alt + R** para empezar a grabar (es la Barra de juegos de Xbox; si no
   arranca, abrila con **⊞ Win + G** y usá el botón de grabar del panel *Capturar*).
3. **Verificá que el micrófono esté encendido**: en la barrita que aparece, el ícono del
   micrófono **no debe tener una barra cruzada**. Si la tiene, hacé clic para activarlo —
   el atajo es **⊞ Win + Alt + M**.
4. Para terminar, **⊞ Win + Alt + R** otra vez.
5. El video queda en **`Vídeos\Capturas`** como `.mp4`.

> Si la Barra de juegos no aparece: **Configuración → Juegos → Barra de juegos de Xbox**, y
> activala. En Windows 11 también sirve la **Herramienta de Recorte** (⊞ Win + Shift + S → pestaña
> de grabación), pero asegurate de habilitar el micrófono en sus opciones.

### 🐧 En Linux

**Lo más confiable es OBS Studio** (`sudo apt install obs-studio`, o el equivalente de tu distro):

1. Abrilo. En **Orígenes** (abajo a la izquierda) → **+** → **Captura de pantalla** (en Wayland
   puede llamarse *Captura de pantalla (PipeWire)*) → Aceptar.
2. **+** otra vez → **Captura de entrada de audio** → elegí tu micrófono.
3. Botón **Iniciar grabación** (abajo a la derecha). Para terminar, **Detener grabación**.
4. El video queda en tu carpeta de videos; **Archivo → Mostrar grabaciones** lo abre.

*Alternativa sin instalar nada (solo GNOME):* **Ctrl + Alt + Shift + R** inicia y detiene la
grabación. **Pero en GNOME anterior a la versión 46 graba sin audio**, lo que no sirve acá.
Comprobalo con una toma de 10 segundos antes de confiarle la buena; si no tiene audio, usá OBS.

---

## Paso 4 · Qué decir (el guion)

Alcanza con **un minuto y medio a dos minutos**. No improvises: estos dos casos están elegidos
porque recorren **los dos caminos distintos** del agente, que es justo lo que la pauta pide ver.

**Primero, a cámara, decí en voz alta** (esto da trazabilidad a la evidencia):

> *"Soy [tu nombre], del grupo Durán, Reyes y Muñoz. Hoy es [fecha]. Esta es la evidencia del
> canal de voz del trabajo final, en sabores.etmk.cl barra voz."*

**Caso 1 — una consulta** (recorrido `consultar`). Apretá 🎤 y decí:

> *"¿Qué platos chinos son sin gluten y sin maní?"*

Esperá que el dictado lo escriba, apretá **Enviar**, y **dejá que termine de hablar**. Vas a ver
la ruta abajo de la respuesta (`router:consultar → …`).

**Caso 2 — una cotización con clima** (recorrido `cotizar`). Apretá 🎤 y decí:

> *"Cotiza un cumpleaños de cuarenta personas el próximo sábado en Pirque, al aire libre, con
> ceviche, causa limeña y pollo con maní."*

Enviá y dejá que lea la respuesta completa. Acá se ve lo interesante: **consulta el clima real**
y, según el pronóstico, ajusta el menú o agrega carpa.

**Si querés un tercer caso que luce mucho** (opcional, 20 segundos más):

> *"Cotiza un almuerzo de treinta personas en Mendoza el jueves, al aire libre."*

Mendoza va por un camino distinto —**MCP** en vez de A2A— y con el pronóstico de lluvia de estos
días es probable que dispare la **regla de carpa obligatoria**.

> **Si el dictado entiende mal una palabra**, no empieces de nuevo: el campo de texto es
> **editable a propósito**, corregí ahí y enviá. Que se vea la corrección no es un problema.

---

## Paso 5 · Entregar el archivo

1. **Mirá el video antes de mandarlo.** Dos cosas: que **se escuche tu voz** y que **se escuche
   la respuesta del sistema**. Si falta el audio del sistema, probablemente usaste audífonos.
2. **Que no se vea ninguna clave.** Si quedó, grabá de nuevo.
3. **Nombralo así:** `voz_<tu-nombre>_20261201.mp4` (o `.mov`).
4. **Mandáselo a Ezequiel**, que lo guarda en el repositorio.

> **Sobre el tamaño:** si el archivo pasa de **25 MB**, avisá antes de mandarlo. Un video grande
> infla el repositorio para siempre, y GitHub **rechaza** cualquier archivo de más de 100 MB. Dos
> minutos a 720p suelen quedar bajo los 20 MB; si quedó más grande, se puede recomprimir.

El destino en el repositorio es `evidencias/entrega/voz/`, junto a un `EVIDENCIAS.md` que diga
qué se ve y en qué minuto. Eso lo arma Ezequiel.
