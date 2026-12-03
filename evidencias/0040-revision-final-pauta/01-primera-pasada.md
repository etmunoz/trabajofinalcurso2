<!--encabezado-grupo-->
> **Archivo:** `evidencias/0040-revision-final-pauta/01-primera-pasada.md`  
> **Objetivo:** Primera pasada de contraste con la pauta: base, ampliaciones y cuatro huecos.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261203
<!--/encabezado-grupo-->

# Contraste con la pauta — revisión del 2026-12-02

**Qué es esto:** una revisión independiente de `docs/Pauta_tarea_final_Curso_2.pdf` contra lo que
hay hoy en el repositorio y en el servicio desplegado. No reutiliza conclusiones anteriores: cada
criterio se volvió a mirar en el código, en la evidencia o llamando al sistema.

**Qué NO es:** una garantía de nota. Dice qué está demostrado, con qué, y dónde un revisor podría
tropezar.

---

## Veredicto en una tabla

| | Criterio | Puntos | Estado |
|---|---|---|---|
| **Base** | Agente principal (router + ReAct) | 1,0 | ✅ demostrado |
| | Delegación A2A | 0,5 | ✅ demostrado |
| | Seguridad | 0,5 | ✅ demostrado |
| | Resiliencia | 0,5 | ✅ demostrado |
| | Despliegue + registro | 0,5 | ✅ demostrado |
| **Ampliaciones** | GraphRAG | +1,0 | ✅ demostrado |
| | RAG documental | +0,5 | ✅ demostrado |
| | MCP | +0,5 | ✅ demostrado (por servidor propio) |
| | Memoria persistente | +0,5 | ✅ demostrado |
| | Evaluación / control | +0,5 | ✅ demostrado (paso de reproducción corregido) |
| | Observabilidad avanzada | +0,5 | ✅ demostrado |

Declaradas seis ampliaciones para un tope de +3,0. Es deliberado y está bien pensado: la pauta dice
que *"un extra fallido no descuenta puntos de la base"*, así que sobra una.

**Lo que falta no son puntos, es frescura y dos trámites.** Ver §Huecos.

---

## Base (3,0)

### 1 · Agente principal: enrutamiento y ejecución (1,0)

**Qué pide:** el mismo agente como router y worker. Dos solicitudes que activen flujos distintos.
Un ciclo ReAct con **condición de parada explícita**.

**Qué hay, verificado en el código hoy:**

- `src/agente_catering/prompts.py` define **cinco intenciones**: `cotizar`, `modificar`,
  `consultar`, `confirmar`, `fuera_alcance`. Es un router de verdad, no un `if` con dos ramas.
- Las paradas **P1–P4 están nombradas en el código**, no solo en la documentación
  (`src/agente_catering/graph.py:231-269`): P1 el modelo responde sin herramientas, P2 tope
  `MAX_PASOS_REACT` (6), P3 una herramienta falla dos veces, P4 una herramienta devuelve
  fuera de límite.
- **La parada queda escrita en la respuesta**, que es lo que la pauta quiere ver: la ruta termina
  en `react:paso6:parada_P1`.

**Evidencia más fuerte:** el fotograma `evidencias/0039-canal-de-voz/fotogramas/05-ruta-react-completa.jpg`,
donde se lee la ruta entera en pantalla, en producción:

```
guardia_entrada → router:cotizar → extraer_datos → validar_limites:ok → react:paso1 →
herramienta:verificar_restricciones → react:paso2 → herramienta:costear_menu → react:paso3 →
herramienta:consultar_clima_evento → react:paso4 → herramienta:aplicar_reglas_clima →
react:paso5 → herramienta:calcular_logistica → react:paso6:parada_P1 → armar_cotizacion →
registrar_ejecucion → guardia_salida
```

Seis pasos, cinco herramientas, parada P1. **No hay que creerle a un diagrama.**

Los dos recorridos distintos están en el mismo juego de evidencia: `router:cotizar` con ReAct
completo frente a `router:consultar` con `herramienta:buscar_documentos` y parada en el paso 2
(fotograma `02-consulta-rag-receta.jpg`).

**Veredicto: cumplido, y con margen.** La pauta pide un flujo con ReAct; hay varios.

### 2 · Delegación A2A (0,5)

**Qué pide:** mostrar el encargo, la respuesta del especialista y **dónde se usa**.

Lo tercero es lo que suele faltar, y acá es lo más visible. En el fotograma `05` se lee:

```
Condición climática (fuente: agente meteorologia vía A2A):
  Nublado, 17.8–31.1 °C, lluvia 0.0 mm (0 %)
  [C3] Calor (31.1 °C): toldo, bebestibles ×1,5 y platos sensibles al calor solo con estación refrigerada.
...
  · toldo × 100 — $250.000, C3
  · estacion frio × 1 — $80.000, C3
```

El resultado del especialista **cambia la cotización**: dos líneas de logística que no existirían
sin él, etiquetadas con la regla que las puso. El registro guarda `delegaciones`.

**Veredicto: cumplido.** Es de lo mejor que tiene la entrega.

### 3 · Seguridad (0,5)

La pauta pide **dos cosas distintas**, y conviene no confundirlas.

**(a) Una solicitud sin acceso válido se rechaza.** Verificado **hoy, contra producción**:

```
POST https://sabores.etmk.cl/api/consulta sin sesión  →  HTTP 401
```

Y el gateway no está publicado: `etmk.cl:8820` y `:8824` no responden desde fuera (solo escuchan en
`127.0.0.1`). Comprobado hoy con `curl`, con timeout.

**(b) El agente bloquea una acción no autorizada SIN ejecutarla.** Esto está mejor resuelto de lo
que la pauta exige. En `graph.py:344`, el control de permisos ocurre **antes** de cualquier
escritura, y el mensaje lo dice explícitamente:

> *"Acción bloqueada: {motivo} **No se ejecutó confirmar_pedido**; la cotización N° {id} sigue en
> estado «{estado}»."*

La respuesta nombra el efecto que **no** ocurrió. Un revisor puede comprobarlo mirando la cotización
antes y después.

**De yapa, no pedido:** hay un guardrail de entrada que bloquea inyecciones antes del router
(`guardia_entrada:bloqueado`), con 23 casos adversos en `evidencias/0020-qa-adversa/`.

**Veredicto: cumplido, las dos mitades.**

### 4 · Resiliencia (0,5)

**Qué pide:** provocar un fallo y mostrar qué hace el flujo, **sin inventar resultados ni repetir
indefinidamente**.

Hay cuatro capas, verificadas en el código:

1. **Modelo principal → `MODELO_RESPALDO` → ruta determinista** (`graph.py:108-137`). El respaldo
   queda registrado en `modelo_usado`, a la vista.
2. **A2A caído → réplica local**, con reintentos acotados.
3. **Clima: Open-Meteo → MET Norway** (ADR-0003), y si ninguna responde, **regla C7**: carpa y
   estufas quedan como líneas **opcionales** y se dice que no hubo pronóstico. **No inventa clima.**
4. **Parada P3**: una herramienta que falla dos veces corta el ciclo. Eso es exactamente el "no
   repetir indefinidamente".

La evidencia del fallo provocado es fuerte porque **se detuvo de verdad `tfc2-langgraph`**
(registro 0019), no se simuló: `delegaciones: A2A: réplica local (A2A falló (AgenteNoDisponible))`,
`desenlace: fallback (P1)`.

**Veredicto: cumplido.** Las cuatro capas con una sola es suficiente para la pauta; tener cuatro es
margen, no relleno.

### 5 · Despliegue + registro (0,5)

**Qué pide:** que el docente pueda enviar una solicitud, y un registro simple de qué flujo se
ejecutó y cómo terminó.

Los tres sitios responden hoy (302/303 a login, que es lo correcto):
`sabores.etmk.cl`, `monitorsabores.etmk.cl`, `administrasabores.etmk.cl`.

El registro **no es simple, es generoso**. La tabla `ejecuciones`
(`src/agente_catering/registro.py:25`) guarda: `id, ts, usuario, rol, hilo, intencion, ruta,
herramientas, delegaciones, reglas_clima, modelo_usado, desenlace, duracion_ms, pregunta, estado,
error, ts_fin`.

Y la respuesta trae el `id_ejecucion`, que es la llave para cruzar: `GET /api/ejecuciones/<id>`
devuelve esa fila. **Ese cruce es justo lo que la pauta llama "vincular el resultado con el
registro".**

**Veredicto: cumplido.**

---

## Ampliaciones (+3,0, tope alcanzado)

| Ampliación | Prueba que el revisor repetiría | Estado |
|---|---|---|
| **GraphRAG** (+1,0) | Menú con un plato por cocina, sin gluten ni maní, al aire libre a 33 °C | ✅ 454 aristas; cita el recorrido (`chilena ←ES_DE– Ajiaco`) |
| **RAG documental** (+0,5) | *"Si llueve y cancelo a 5 días, ¿me devuelven el anticipo?"* | ✅ cita `condiciones_contrato.md`; 57 fragmentos indexados |
| **MCP** (+0,5) | Clima de Mendoza | ✅ por **servidor MCP propio** (ADR-0002) |
| **Memoria persistente** (+0,5) | Cotizar → cerrar el navegador → volver → *"agrega 20 personas"* | ✅ `PostgresSaver`; probada con reinicio real |
| **Evaluación / control** (+0,5) | 26 casos versionados + aprobación humana | ✅ eval corre en la suite · ⚠️ **ver hueco C** |
| **Observabilidad** (+0,5) | Diagnóstico con trazas: 1675 ms de 3884 son `clasificar` | ✅ visor en el monitor |

**Sobre el MCP, una honestidad que conviene mantener:** Meteosource **sigue rechazando su clave**.
Eso no se ocultó — se construyó un servidor MCP propio y la traza muestra la degradación
*ocurriendo*. Es mejor evidencia que un camino feliz, y así está contado. No lo maquillen.

**La prueba de memoria persistente es la mejor pensada de las seis:** la original era un reinicio
de servicios, que el revisor **no puede repetir** porque no tiene el servidor. La declarada es
*cerrar el navegador y volver*, que sí puede hacer solo. Eso es diseñar para quien revisa.

---

## Ficha mínima para reproducirlo (pauta, pág. 3)

Los seis ítems están en el `README.md`, sección "Ficha de entrega":

| Ítem | Estado |
|---|---|
| Alcance y flujos | ✅ |
| Entorno | ✅ |
| Acceso al servicio | ✅ con URL, autenticación y `curl` listo para copiar |
| Configuración | ✅ **solo nombres de variables**, como pide la pauta |
| Datos de ejemplo | ✅ catálogo, documentos RAG, 26 casos, pronósticos fijos |
| Evidencias | ✅ `evidencias/entrega/EVIDENCIAS.md`, por criterio |

**Credenciales fuera del repositorio:** cumplido. `CREDENCIALES.txt` y `CLAVE-COORDINADOR.txt` están
en `.gitignore`, y CI corre un escaneo de firmas de secretos sobre lo versionado en cada PR.

---

## Huecos

Ninguno cuesta puntos hoy. Los cuatro son de **frescura** o de **trámite**, y el primero es el que
puede doler.

### A · La evidencia en vivo es del 2026-11-30. El sistema cambió mucho desde entonces.

`evidencias/0020-qa-adversa/qa_vivo_20261130_1947.json` cubre **14/14** criterios contra el sitio
desplegado — pero la fecha es **hace dos días**, y desde ahí entraron los registros 0028 a 0039:
usuarios unificados, roles, aprobación movida a administración, observabilidad completa, y los
cuatro arreglos del canal de voz desplegados **hoy**.

La pauta dice que la persona revisora *"contrastará el comportamiento observado con las
evidencias"*. Si una ruta, un texto o un código de estado cambió, **la evidencia deja de calzar con
lo que el revisor ve**, y eso se lee como descuido aunque el sistema esté bien.

**Qué hacer:** volver a correr `tools/qa_entrega.py` contra el desplegado y reemplazar el JSON.
Verifiqué que esa herramienta **no** toca la ruta que se movió, así que debería pasar limpia.

> Ojo: escribe cotizaciones reales en la base de producción. Es lo que ya hizo antes, pero conviene
> saberlo.

### B · Las credenciales de prueba obligan a cambiar la clave al primer ingreso

Comprobado hoy llamando al sitio: el login del usuario `vendedor` responde 302 y redirige a
**"Cambiar clave"**. Es por diseño (`debe_cambiar=1` en `tools/usuarios_bootstrap.py:99`), y la
razón es buena: la clave está escrita en el entorno, así que hay que estrenarla.

Pero choca con cómo revisa el docente. Dos problemas concretos:

1. **Fricción en el primer minuto.** Lo primero que ve el revisor no es el sistema, es un formulario
   de cambio de clave.
2. **Son dos profesores.** Si el primero cambia la clave, **la credencial que se entregó deja de
   servir para el segundo**.

**Qué hacer:** estrenar las claves antes de entregar y comunicar las definitivas, o crear una cuenta
por profesor. Lo segundo es más limpio y ya hay precedente (`cristobal` y `jose`).

### C · Dos pasos de reproducción que el revisor no puede ejecutar · ✅ CORREGIDO

**Primero, una corrección a mí mismo.** En la primera pasada escribí que estas filas apuntaban a una
ruta retirada. **Era falso, y por confundir dos cosas con el mismo nombre:**

- `POST /aprobar` del **gateway** (`src/api/app.py:192`) — **existe y funciona**: exige `API_KEY` y
  rol `supervisor`, y devuelve **403** a cualquier otro. La evidencia del registro 0019 es sobre
  **este**, y es correcta.
- `/aprobar` del **monitor** — un formulario web que sí se retiró (registro 0036) y hoy responde
  410. No es el de la evidencia.

**El problema real es otro, y más fino:** el gateway escucha **solo en 127.0.0.1** (verificado hoy:
`etmk.cl:8820` no responde desde fuera). O sea que el paso de reproducción nombraba un endpoint que
**el revisor no puede llamar**, y no decía dónde lo hace una persona.

Es el mismo descuido que la entrega ya había evitado en la memoria persistente: ahí se dieron cuenta
de que el revisor no puede reiniciar servicios y declararon una prueba que sí puede correr solo.
Acá no se aplicó la misma idea.

**Qué se hizo:** las dos filas ahora describen **lo que el revisor puede hacer** —entrar a
`administrasabores.etmk.cl/aprobaciones` con una cuenta `supervisor`— y mencionan el endpoint
interno entre paréntesis. Se agregó además una nota que distingue los dos «aprobar» y explica que
el 410 del monitor es deliberado, no un servicio caído.

### D · Dos cosas que no pude verificar, y lo digo en vez de suponerlo

- **Si las cuentas `cristobal` y `jose` existen en producción.** El bootstrap solo cambia el rol de
  usuarios **que ya existan** (`"no existe en la tabla: no se puede poner en 'lector'"`). Si nunca
  se crearon, se saltaron en silencio. Se confirma entrando a `administrasabores.etmk.cl` →
  Usuarios.
- **El comportamiento del sitio con sesión iniciada.** No tengo una credencial utilizable sin
  romper la del `.env`, así que los cuatro arreglos del canal de voz los verifiqué contra el código
  que los servicios tienen cargado, no pidiendo la página. Es sólido, pero no es lo mismo.

---

## Qué haría antes de entregar, en orden

1. **Volver a correr el QA en vivo** y reemplazar el JSON de evidencia. Es el hueco A, el único con
   riesgo real.
2. **Resolver las credenciales de los profesores** (hueco B): una cuenta por profesor, con la clave
   ya estrenada.
3. ~~Corregir las dos filas de `/aprobar`~~ (hueco C). **Hecho.**
4. **Confirmar que `cristobal` y `jose` existen** (hueco D).
5. **Repetir el ensayo del guion de demo**, idealmente con Fabio leyéndolo —no quien lo escribió—,
   el día antes. El ensayo anterior encontró un fallo crítico en el primer bloque.

---

## Una observación que no es sobre la pauta

Las grabaciones de voz se hicieron para **cumplir** un requisito propio que, verificado, **la pauta
nunca pidió**: las palabras «voz», «audio», «grabación» y «micrófono» no aparecen ni una vez en las
cuatro páginas. Y esas grabaciones encontraron **cuatro defectos en producción** que 444 pruebas
automáticas no veían.

El trabajo que no sumaba puntos fue el que encontró los errores. Vale la pena recordarlo al decidir
qué hacer con el tiempo que queda: **mirar lo que ya existe rinde más que agregar algo nuevo.**
