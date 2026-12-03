<!--encabezado-grupo-->
> **Archivo:** `evidencias/0040-revision-final-pauta/02-segunda-pasada.md`  
> **Objetivo:** Segunda pasada: bitácora, enlaces y contenido del eval; confirma lo corregido.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261203 · **Última modificación:** 20261203
<!--/encabezado-grupo-->

# Contraste con la pauta — segunda revisión, 2026-12-02 (tarde)

**Qué cambió desde la primera.** Esta pasada no repite la anterior: verifica lo que entonces no se
miró —la bitácora, los enlaces internos, el contenido del eval, la deuda marcada en el código— y
vuelve a comprobar lo que se corrigió en el intertanto.

**Resultado corto:** la base y las seis ampliaciones siguen demostradas. **Queda un solo pendiente
real**, y está bloqueado por una credencial, no por el sistema.

---

## Lo que se corrigió desde la primera revisión

| Hueco de la v1 | Estado |
|---|---|
| **C** · pasos de aprobación que el revisor no puede ejecutar | ✅ corregido (`e731251`) |
| **D** · confirmar que `cristobal` y `jose` existen | ✅ confirmado por el PM |
| **B** · credenciales de los profesores | ✅ el texto que verán ya no les miente (`f791434`, desplegado y en servicio) |
| **A** · QA en vivo del 2026-11-30 | ⬜ **sigue abierto** — ver §Lo único que falta |

En el camino aparecieron **tres cosas más** que esta pasada encontró y cerró. Están al final.

---

## Base (3,0) — verificada de nuevo

| # | Criterio | Verificado cómo, hoy | Estado |
|---|---|---|---|
| 1 | Router + ReAct con parada explícita | 5 intenciones en `prompts.py`; paradas P1–P4 nombradas en `graph.py:231-269`; la parada queda **escrita en la respuesta** (`react:paso6:parada_P1`) | ✅ |
| 2 | Delegación A2A | el resultado del especialista **cambia la cotización**: dos líneas de logística etiquetadas `C3` que no existirían sin él | ✅ |
| 3 | Seguridad (las dos mitades) | `POST /api/consulta` sin sesión → **401** (llamado hoy); el bloqueo **nombra el efecto que no ocurrió**: *"No se ejecutó confirmar_pedido; la cotización sigue en «borrador»"* | ✅ |
| 4 | Resiliencia | cuatro capas: modelo → respaldo → ruta determinista; A2A → réplica local; Open-Meteo → met.no → **C7 sin inventar clima**; parada **P3** contra el bucle | ✅ |
| 5 | Despliegue + registro | tres sitios responden; `ejecuciones` guarda 17 columnas; el `id_ejecucion` de la respuesta cruza con `GET /api/ejecuciones/<id>` | ✅ |

**Lo más fuerte que tiene la entrega**, y conviene que se muestre primero: el fotograma
`evidencias/0039-canal-de-voz/fotogramas/05-ruta-react-completa.jpg`, donde se lee **en pantalla, en
producción**, la ruta completa:

```
guardia_entrada → router:cotizar → extraer_datos → validar_limites:ok → react:paso1 →
herramienta:verificar_restricciones → react:paso2 → herramienta:costear_menu → react:paso3 →
herramienta:consultar_clima_evento → react:paso4 → herramienta:aplicar_reglas_clima →
react:paso5 → herramienta:calcular_logistica → react:paso6:parada_P1 → armar_cotizacion →
registrar_ejecucion → guardia_salida
```

Cuatro criterios de base en una sola imagen: enrutamiento, ReAct con parada, A2A y el registro.

---

## Ampliaciones (+3,0, tope alcanzado con seis declaradas)

Esta vez se revisó **el contenido** del eval, no solo que corriera. Cada uno de los 26 casos declara
`escenario`, `entrada`, **`pronostico` fijo**, y el resultado esperado en `intencion`, `desenlace`,
`reglas` y `delegacion`.

Eso importa por dos razones: es exactamente lo que la pauta pide para esa ampliación —*"conjunto de
casos versionado y ejecutado con resultados esperados"*— y el pronóstico fijo lo hace
**determinista y sin red**, así que el revisor obtiene lo mismo que nosotros. Un eval que dependiera
del clima real daría distinto cada día y no probaría nada.

Las otras cinco (GraphRAG, RAG, MCP, memoria, observabilidad) se verificaron en la pasada anterior y
no cambiaron.

**La honestidad del MCP conviene mantenerla tal cual está escrita:** Meteosource sigue rechazando su
clave, y en vez de taparlo se construyó un servidor propio y **la traza muestra la degradación
ocurriendo**. Es mejor evidencia que un camino feliz.

---

## Lo que esta pasada revisó por primera vez

### La bitácora está completa (39/39), con un hueco explicable

39 prompts, 39 respuestas, 38 carpetas de evidencia. **Falta la del registro 0021** (`monitor-csrf`).

No es un olvido: su evidencia son **6 casos en `tests/test_monitor_csrf.py`**, y está dicho en la
respuesta. Es defendible —la prueba automática es mejor evidencia que una salida pegada— pero deja
un salto visible en la numeración (0020 → 0022).

**Sugerencia, no defecto:** una línea en el índice diciendo que el 0021 tiene su evidencia en la
suite evita que alguien lo lea como un registro perdido.

### Los 349 enlaces internos de la documentación funcionan

Se recorrieron todos los enlaces relativos de `README.md`, `docs/`, `evidencias/`, `deploy/`,
`prompts_ejecutados/` y `respuestas/`: **349 enlaces, 0 rotos**.

Importa más de lo que parece. La pauta dice que la persona revisora *"seguirá la documentación"*. Un
enlace muerto en medio de ese recorrido daña la credibilidad de todo lo demás.

### No hay deuda marcada en el código

Cero `TODO`, `FIXME` o `HACK` en `src/` y `tools/`. (Los `TODO` que aparecen en un `grep` ingenuo son
la palabra española *todo*, no marcadores.)

---

## Lo único que falta

### El QA en vivo sigue siendo del 2026-11-30 — y está bloqueado por una credencial

`evidencias/0020-qa-adversa/qa_vivo_20261130_1947.json` cubre **14/14** criterios contra el sitio
desplegado, pero desde esa fecha entraron los registros 0028 a 0039. La pauta dice que el revisor
*"contrastará el comportamiento observado con las evidencias"*.

**Por qué no se pudo correr:** `tools/qa_entrega.py` necesita una cuenta de rol vendedor **con la
clave ya estrenada**. Las dos cuentas de prueba (`vendedor`, `comprador`) se crean con
`debe_cambiar=1`, y con esa marca la API responde:

```
POST /api/consulta  →  409 {"error": "debe cambiar su clave"}      (src/canales/web.py:591)
```

No es un defecto: es el diseño, y es el mismo que protege a los profesores. Pero significa que
**el QA lo tiene que lanzar alguien que pueda usar una cuenta con la clave ya definida**.

**Cómo cerrarlo, en un paso:**

```bash
QA_USUARIO=<cuenta con clave ya estrenada> QA_CLAVE=<su clave> \
  uv run python tools/qa_entrega.py
```

Basta **una** cuenta, y conviene que **no** sea supervisor: una de las pruebas pide un descuento del
15 % y espera que quede `pendiente_aprobacion`. Un supervisor lo aprobaría solo y esa prueba
dejaría de medir lo que mide.

Escribe `evidencias/entrega/qa_vivo_<fecha>.json`. Después de eso queda reemplazar la referencia en
el índice de evidencias.

> **Advertencia:** escribe cotizaciones reales en la base de producción. Es lo que ya hizo el
> 2026-11-30.

---

## Tres cosas que esta pasada encontró y cerró

Ninguna costaba puntos, las tres se leían mal.

**1 · El README decía «medido hoy: 310 passed» cuando van 462.** Es lo primero que lee quien revisa,
y una cifra presentada como recién medida que no calza es peor que no darla. Corregido (`ff858c1`).

**2 · `docs/adopcion_ingenieria.md` decía «ni CI configurado».** Dejó de ser cierto el 2026-11-30:
GitHub Actions corre dos jobs en cada PR. Lo que **sí** sigue faltando —linter, type-check, análisis
de seguridad bloqueantes— quedó dicho aparte, que es la parte honesta de esa fila. Corregido
(`ff858c1`).

**3 · La pantalla de estreno de clave le mentía a los profesores.** Decía *"tu clave es la misma
para todo el grupo"*, falso para una cuenta con clave individual —que es justo su caso—. Un revisor
que lee eso sobre su propia credencial concluye que le dieron una cuenta compartida, **mientras
evalúa el criterio de seguridad**. Corregido, desplegado y en servicio (`f791434`).

---

## Qué haría antes de entregar, en orden

1. **Correr el QA en vivo** con una cuenta utilizable y reemplazar el JSON. Es el único pendiente.
2. **Entregar las credenciales** con una línea de aviso: *"la primera vez el sistema les pedirá
   definir su propia clave en sabores.etmk.cl; después vuelven al monitor"*. La pantalla ya lo
   explica bien; saberlo de antemano evita que se lea como un tropiezo.
3. **Repetir el ensayo del guion**, con Fabio leyéndolo —no quien lo escribió— el día antes. El
   ensayo anterior encontró un fallo crítico en el primer bloque.
4. *(Opcional)* Una línea en el índice sobre el registro 0021, para que el salto de numeración no se
   lea como un registro perdido.

---

## Lo que esta revisión deja como lección

La primera pasada encontró cuatro huecos. Esta, con los mismos criterios, encontró otros tres —y
**ninguno de los siete estaba en el código**: estaban en lo que el proyecto *dice* de sí mismo. Un
conteo viejo, una fila que describía un pasado, un texto que afirmaba algo falso sobre una
credencial.

El sistema lleva días estable. La documentación es lo que envejece, y envejece **en silencio**:
nada falla, ninguna prueba se pone roja. La única forma de encontrarlo es volver a leerla contra lo
que hay, que es exactamente lo que hará la persona que nos evalúe.
