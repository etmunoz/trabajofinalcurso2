<!--encabezado-grupo-->
> **Archivo:** `docs/MEJORAS_FUTURAS.md`  
> **Objetivo:** Backlog de mejoras y decisiones pendientes (ampliaciones de la pauta + dudas abiertas)  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261118 1320 · **Última modificación:** 20261203
<!--/encabezado-grupo-->

# Mejoras futuras (backlog)

> ## ✅ Lo que ya está cerrado — léelo antes de abrir un ítem
>
> Este documento acumuló pendientes que **ya se resolvieron**, y eso hacía dudar de cosas que están
> hechas. Al 2026-12-02:
>
> | Era pendiente | Estado | Dónde |
> |---|---|---|
> | Las ampliaciones de la pauta | ✅ **seis declaradas** para un tope de +3,0; las seis operativas y verificadas en vivo | §B |
> | **D8** · el `.env` del Mac apuntaba a `tarea_2` | ✅ cerrada, script corrido | §C |
> | **Durabilidad** de los hilos de los especialistas | ✅ **evaluada: no se justifica**, con el por qué | §D |
> | **Memoria persistente** del agente principal | ✅ PostgreSQL (`PostgresSaver`), probada con reinicio real | ADR-0001 |
> | **MCP** sin evidencia propia | ✅ operativo por el servidor propio | ADR-0002 |
> | Una sola fuente de clima | ✅ dos fuentes | ADR-0003 |
> | Credencial compartida entre monitor y administración | ✅ una tabla de usuarios con roles | ADR-0004 |
> | Sin forma de saber qué está lento ni dónde se pega | ✅ traza, salud externa, visor y auditoría | ADR-0005 |
> | **Canal de voz** sin evidencia grabada | ✅ cuatro grabaciones, con fotogramas y transcripciones | registro 0039 |
> | Cuatro defectos del canal de voz (Markdown hablado, «dólares», id recitado, «Pirque Y») | ✅ arreglados, desplegados y en servicio | PR #24, registro 0039 |
>
> **Lo que sigue realmente abierto es corto:** los **manuales del núcleo**, la **seguridad formal**
> (modelo de amenaza y matriz de autorización — los controles existen y están probados; falta el
> documento), la **poda automática** de la traza (`traza.podar()` existe; **nadie la llama**)
> y los ítems de §A/§D que siguen marcados como tales.
>
> *(La observabilidad salió de esta lista el 2026-12-02: dejó de ser una reserva y es la sexta
> ampliación declarada — ver §B. Estaba cerrada ahí y abierta acá, que es justo lo que este
> documento no debe hacer.)*
>
> **Si un ítem dice "evaluar si…", escribe la evaluación cuando la hagas.** Dejarlo como pregunta
> hace que meses después nadie sepa si es un hueco o una decisión.

## Qué es este documento (y qué no)

Nació como "ideas y trabajo acordado pero **no implementado**". **Ya no es eso**, y pretender que lo
sigue siendo fue lo que lo volvió confuso: hoy conviven acá tres cosas de naturaleza distinta, y
leer una línea sin saber cuál de las tres es hace dudar de cosas que están hechas.

| Marca | Qué significa | Qué hacer con eso |
|---|---|---|
| **⬜ PENDIENTE** | trabajo acordado y **no hecho** | tomarlo, o decidir que no se hace |
| **✅ CERRADA** | decisión ya tomada, con su **por qué** | leerla; **no** volver a abrirla |
| **📌 REGLA** | restricción permanente, no se "completa" nunca | cumplirla; vive en las reglas, acá solo el puntero |

**Convención, para que no vuelva a pasar:** un ítem **nunca** se escribe como pregunta abierta
(*"evaluar si…"*, *"¿conviene…?"*) sin fecha ni dueño. Cuando la evaluación se hace, **se escribe la
respuesta y el por qué en el mismo ítem** — aunque la respuesta sea "no se hace". Dejarlo como
pregunta hace que meses después nadie sepa si es un hueco o una decisión. De los ítems de este
documento, **dos** estuvieron así: la durabilidad de los hilos (§D.1) y los dos campos de clima
(§D.3), los dos **resueltos** y listados como pendientes.

**Estado del proyecto:** la infraestructura y la persistencia están listas (Hitos 0–2) y **el caso
de catering está completo y desplegado** (Hitos 3–8 del [`ROADMAP.md`](../ROADMAP.md)).

Al tomar un ítem: dejar su registro en `prompts_ejecutados/` + `respuestas/` + `evidencias/` y
actualizar [`ARQUITECTURA.md`](ARQUITECTURA.md) en el mismo commit (reglas §10). Fuentes:
[`ROADMAP.md`](../ROADMAP.md), [`PLAN.md`](../PLAN.md) §7–§9 y
[`docs/PROPUESTA.txt`](PROPUESTA.txt) §6–§8.

## A. Rewiring del clon · ✅ CERRADA (Hito 1)

El aislamiento respecto de `tarea_2_curso_2` está completo: `langgraph.json` y `src/fichas.py` con los
**4** agentes conservados, el default de `A2A_GRAFOS_LOCALES` en `src/coordinador/catalogo.py` corregido,
y la suite en verde (`pytest -q` → **191 passed, 10 skipped** el 2026-11-28; hoy va en **462**).

Lo que queda de esta línea, menor:

- **`tools/reset_evaluador.py` quedó roto** por la migración del Hito 2: apunta a `logs/memoria.sqlite`,
  que ya no existe (el store vive en PostgreSQL+InMem). Hay que reescribirlo contra `src/memoria/bd.py`
  o retirarlo.
- **Scripts heredados sin consumidor claro** en este proyecto: `tools/coordinador_web.py`,
  `tools/evidencia_robustez.py`, `tools/empaquetar_entrega.py` (ver `docs/adopcion_ingenieria.md`).
- **`src/agente_meteorologia/bd_clima.py`** sigue usando `logs/clima.sqlite` (caché de pronósticos).
  Declarado **fuera del alcance** de "sin SQLite" (no es dato de la app); confirmar o migrar.

## B. Ampliaciones de la pauta (PROPUESTA §7) · ✅ **seis declaradas y operativas** (cinco al 2026-12-01; la observabilidad se sumó el 2026-12-02)

GraphRAG (`src/agente_catering/grafo.py`, tabla `grafo_aristas`), RAG documental (`data/catering/politicas/`
+ recetas, índice `tfc2_catering_rag`), MCP Mendoza (`clima.py`), memoria persistente (PostgresSaver) y
control/eval (`aprobacion.py` + `evals/casos_catering.jsonl`, 26 casos) están **desplegadas y
comprobadas llamando al sistema**
([`evidencias/entrega/estado_operativo_20261201.txt`](../evidencias/entrega/estado_operativo_20261201.txt)).
Lo que queda acá es **mejora, no deuda de la entrega**:

- **Temporada** en el grafo (Ingrediente –DISPONIBLE_EN→ Temporada): no se modeló porque ningún flujo la usa.
- **Bebestibles × 1,5 (C3)**: hoy es un aviso de texto; no ajusta cantidades en el costeo.
- **✅ CERRADA · observabilidad (+0,5)**: ya no es reserva — está **construida, desplegada y
  declarada** como sexta ampliación (ADR-0005, registros 0032–0034). La pauta admite dos pruebas y
  se presenta la del *diagnóstico con trazas y métricas*: una consulta de 3884 ms donde se ve que
  **1675 ms son el nodo `clasificar`**.

  Lo que queda de la idea original, ahora como mejora y **con datos para hacerla**: comparar router
  por palabras clave vs LLM con las mismas 26
  entradas, midiendo `duracion_ms` y `modelo_usado` de `ejecuciones`.
- **Parseo Meteosource**: el formato de `get_forecast` se lee de forma tolerante
  (`clima._recorrer_dias`). **No se pudo verificar nunca en vivo** y probablemente no se pueda: su
  clave está rechazada. Si algún día se renueva, ese parseo es lo primero a comprobar — hoy el
  camino MCP lo cubre el **servidor propio** (ADR-0002), que devuelve la forma nativa del proyecto
  y no necesita ese parseo.
- **`prob_lluvia` en el camino de respaldo**: MET Norway no la publica, así que con Open-Meteo
  caído el campo viene en `null` (ADR-0003). No apaga reglas —C1/C2 disparan por milímetros y
  condición—, pero una tercera fuente que sí la entregue mejoraría la sensibilidad de C2.

## C. Decisiones D1–D8 (PLAN §9) · ✅ **las ocho cerradas**

- **D1 · ¿Dónde vive `agente_catering`?** ✅ **RESUELTA: capa FastAPI con `PostgresSaver`** (habilita
  ReAct durable + `interrupt` + memoria). Ver `reglas_desarrollo.md` §3.1 y ADR-0001.
- **D2 · Entrada del gateway:** ✅ **RESUELTA (2026-11-30)**: `POST /consulta` invoca `agente_catering`, que
  reutiliza `a2a.py`/`catalogo.py`/guardrails del coordinador.
- **D3 · `administrador`:** ✅ **RESUELTA**: se conserva como especialista A2A (no se tocó); el agente
  principal no lo necesita para la pauta.
- **D4 · Store a PostgreSQL:** ✅ **RESUELTA y aplicada** (Hito 2): `src/memoria/bd.py`,
  `src/config/almacen.py` y `src/catalogo/bd_catalogo.py` con el patrón PostgreSQL+InMem.
- **D5 · GraphRAG:** ✅ **RESUELTA**: aristas en PostgreSQL+InMem (tabla propia `grafo_aristas`) y
  recorrido en Python — aislado, sin Neo4j compartido y sin dependencia nueva (networkx no hacía falta).
- **D6 · Nombres de aislamiento:** ✅ **RESUELTA: `tfc2-*`** (servicios, `/etc/tfc2.env`, rol/base PG
  `tfc2`, índice Redis `tfc2_catering_rag`), con los sitios bajo la marca `sabores`. Ya desplegado.
- **D7 · Usuarios:** ✅ **RESUELTA**: las cuentas viven en PostgreSQL (sembradas de `WEB_USUARIOS`). El rol
  `supervisor` se asigna desde la app admin (o `usuarios.crear(..., rol="supervisor")`).
- **D8 · `.env` LOCAL del Mac** ✅ **CERRADA el 2026-12-02.** Se corrió
  [`deploy/localizar_env_mac.sh`](../deploy/localizar_env_mac.sh) y quedó:
  `A2A_BASE=:2027`, los **4** agentes conservados, `8820/8821/8822/8823`, `PG_DSN` → **rol y base
  `tfc2`**, `REDIS_INDEX=tfc2_catering_rag`, correo `sabores@etmk.cl`. Los **cinco secretos**
  (`GOOGLE_API_KEY`, `API_KEY`, `SMTP_PASS`, `CLAVE_INICIAL`, `MONITOR_PASS`) quedaron **intactos**;
  el script no los toca ni los imprime.

  **Estuvo abierta desde el 2026-11-28 y costó algo**, así que vale decirlo: el PR #1 entregó la guía
  y el script, pero **nadie corrió el script**, y en ese tiempo el `.env` siguió apuntando al rol y
  la base **`t2c2`** — la de `tarea_2_curso_2`. Consecuencia real: las corridas locales de este
  proyecto escribieron en esa base. Detalle y limpieza en el registro 0035.

  **Lección:** entregar el script no es resolver el problema. Un pendiente que depende de que alguien
  ejecute algo tiene que decir **quién** y **cuándo**, o se queda abierto meses pareciendo cerrado.

## D. Infra / hardening

> Esta sección mezclaba tres cosas distintas y eso la hacía ilegible: una **decisión ya tomada**,
> una **regla permanente** y una **mejora opcional**. Separadas:

### D.1 · ✅ CERRADA — no es pendiente

- **Durabilidad de los hilos de los especialistas: ✅ EVALUADA, y no se justifica** (2026-12-02).

  **La memoria persistente está hecha** — la duda venía de la redacción anterior, *"evaluar si se
  justifica"*. Son dos cosas distintas:

  - **Los hilos del agente principal**, donde vive la cotización, están en **PostgreSQL**
    (`PostgresSaver`). `agente_catering` corre en la capa FastAPI, que es nuestra, así que compila
    con su propio checkpointer (ADR-0001). Verificado con un **reinicio real** de servicios: la
    cotización N° 4 sobrevivió y aceptó una modificación (registro 0019).
  - **Los hilos propios de los cuatro especialistas** corren bajo `langgraph dev`, cuya persistencia
    es la de la plataforma (`inmem`). Un grafo de `langgraph.json` **no puede** compilar con un
    checkpointer propio.

  **Por qué no se justifica:** el sistema **nunca reanuda** un hilo de especialista. Cada delegación
  abre un contexto nuevo —`a2a.nuevo_context_id()` en `src/agente_catering/clima.py`— porque el
  encargo es pregunta y respuesta: *"dame el pronóstico de Pirque para el sábado"*. Hacerlos
  durables protegería algo que nadie usa, y costaría pasar de `langgraph dev` a `langgraph up`
  (Docker) en la VPS.

  **Cuándo volver a mirarlo:** si un especialista necesitara estado entre llamadas (un diálogo de
  varios turnos, o un `interrupt()` propio). Hoy ninguno lo necesita.

### D.2 · 📌 REGLA permanente — no se "completa" nunca

- **PostgreSQL y Redis son instancias compartidas: somos inquilinos, no administradores.**

  No es falta de permisos: es una regla que nos pusimos, porque esas dos instancias sirven a varios
  proyectos a la vez. Lo que **no** se toca es la **configuración del servidor**:

  | No se toca | Por qué |
  |---|---|
  | `postgresql.conf`, `pg_hba.conf` | un ajuste de memoria o de autenticación para nosotros se lo come también `tarea_2` y `recetario` |
  | instalar o quitar extensiones | caso real: el Redis de la VPS no tiene RediSearch, y la respuesta fue **usar otro Redis**, no instalarle el módulo |
  | `DROP DATABASE`, `DROP ROLE`, limpiezas globales | el que más duele |
  | reiniciar o actualizar el motor | se lleva por delante a los otros proyectos |

  Lo que **sí** hacemos, y alcanza: crear y usar **nuestro rol y nuestra base** (`tfc2`/`tfc2`),
  **nuestro índice** (`tfc2_catering_rag`), y `CREATE TABLE` / consultas / escrituras **dentro de
  nuestra base**. Levantamos nuestras paredes dentro del departamento que nos tocó; no cambiamos la
  instalación eléctrica del edificio.

  No es una tarea del backlog: es [reglas §3.1 y Anexo D](reglas/reglas_desarrollo.md).

  > **Sobre aislar por esquema en vez de por base** (lo preguntó el PM): el aislamiento por **rol y
  > base propios** es **más fuerte** que por esquema, y es lo que pide el Anexo D. Y lo que falló el
  > 2026-12-02 **ningún esquema lo habría evitado**: el `PG_DSN` apuntaba a la **otra base**, así que
  > habríamos aterrizado igual en su `public`. La barrera que sirve es comprobar a qué almacén estás
  > conectado antes de correr algo. Los esquemas tendrían sentido solo si alguna vez hubiera que
  > compartir **una** base entre proyectos; hoy no es el caso.

  **Se rompió una vez, y conviene que quede escrito:** el `.env` del Mac apuntaba al rol y la base
  **`t2c2`** (duda D8, abierta desde el 2026-11-28), así que las corridas locales de este proyecto
  escribieron en la base de `tarea_2_curso_2`. **No lo detectó ninguna regla ni ninguna prueba**: se
  notó porque unos datos sobrevivieron entre dos procesos distintos, lo que con InMem es imposible.
  Detalle y limpieza en el registro 0035.

  **Lo que lo habría evitado:** comprobar `almacen.backend()` y a qué base apunta **antes** de
  cualquier corrida local. Un `PG_DSN` heredado no avisa: simplemente funciona, contra la base
  equivocada.

### D.2b · ⬜ PENDIENTE · limpiar la basura que dejamos en la base de `tarea_2`

- **Dueño: el PM. Cuándo: al final de la entrega** (decidido el 2026-12-02: *"lo revisaremos al
  final, no quiero correr riesgos ahora"*).

  Mientras D8 estuvo abierta, este proyecto creó **doce tablas propias** dentro de la base `t2c2`.
  Está **verificado** —no queda nada que decidir sobre el contenido— que **las doce son nuestras** y
  que **ningún dato de `tarea_2` se tocó**:

  | Tablas | Filas | Cuándo |
  |---|---|---|
  | `pasos`, `externos`, `auditoria`, `ejecuciones` | 364 | 2026-12-02 |
  | `recetas`, `ingredientes`, `receta_items` | 348 | 2026-11-28 |
  | `cotizaciones`, `config`, `usuarios`, `eventos`, `_ping` | 0 | — |

  La prueba de que el catálogo es nuestro: la semilla de `src/catalogo/datos.py` tiene
  **chilena 20 · peruana 10 · china 10** y la tabla en `t2c2` tiene exactamente eso, con nuestro
  esquema (`sensible_calor` existe solo para la regla **C4** de este proyecto). `tarea_2` tenía solo
  `agente_cocinachilena`. Y si hubiera tenido su propia tabla `recetas`, nuestro
  `CREATE TABLE IF NOT EXISTS` no la habría cambiado y los `INSERT` habrían fallado.

  **Intactas, y son de ellos:** `accesos` (2), `conversaciones` (4), `despachos` (3), `perfiles` (1),
  todas del 2026-11-28.

  La sentencia, para cuando se decida correrla:

  ```sql
  DROP TABLE IF EXISTS pasos, externos, auditoria, ejecuciones, cotizaciones,
                       recetas, ingredientes, receta_items, config, usuarios, eventos, _ping;
  ```

  **No se ejecutó**: es la base de otro proyecto y el Anexo D manda preguntar antes (reglas §8).
  Si se deja así, son tablas inertes que el código de `tarea_2` nunca consulta.

### D.3 · ⬜ PENDIENTE, opcional y sin demanda hoy

- **Meteorología: índices adicionales.** UV, calidad del aire y alertas, que Open-Meteo ofrece sin
  clave.

  > **Corrección:** este ítem decía también *"los dos campos extra
  > (`precipitation_probability_max`, `wind_speed_10m_max`) que necesitan las reglas de
  > viento/lluvia"*. **Esos dos ya están hechos**: `openmeteo.py` los pide y las reglas **C2** y
  > **C6** los usan. Estaba listado como pendiente estando resuelto.

  Lo que queda —UV, aire, alertas— **ninguna regla de la propuesta lo usa**, así que es una mejora
  sin demanda. Si alguna vez se agrega una regla que la necesite, el punto de enganche es
  `src/agente_meteorologia/openmeteo.py` y hay que mirar si **MET Norway** también la entrega, para
  no tener una regla que solo funciona con el primario (ADR-0003).

### D.4 · ✅ CERRADA (2026-12-03) · el router clasifica `modificar` donde corresponde `cotizar`

> **Cierre:** `clasificar` (`src/agente_catering/graph.py`) convierte `modificar` en `cotizar` cuando no
> hay cotización a la que referirse: ni número en el texto ni cotización en el hilo. Pruebas:
> `test_d4_*` en `tests/test_catering_grafo.py`. La hipótesis original (relajar `es_pedido_nuevo`) no
> aplicaba: esa función ya no existe y el error venía del LLM, no de las palabras clave.

**Visto en una grabación real** del canal de voz el 2026-12-02
([`evidencias/0039-canal-de-voz/`](../evidencias/0039-canal-de-voz/EVIDENCIAS.md), fotograma
`03-falta-un-dato.jpg`). Se dictó *«3 de diciembre en la comuna de pirque y al aire libre»* —una
cotización nueva, sin número de cotización previo— y el router respondió:

```
guardia_entrada → router:modificar → extraer_datos → pedir_dato → ...
```

**El desenlace fue correcto**: faltaba la cantidad de personas y el agente la pidió. Por eso no se
arregló junto con los cuatro defectos del PR de voz: no cambia lo que el usuario ve.

**Pero la intención queda mal registrada**, y eso sí importa para dos cosas: las métricas de ruteo
del monitor dicen `modificar` donde hubo una cotización nueva, y si alguna vez el flujo de
`modificar` hace algo distinto a `cotizar` antes de pedir el dato, el error dejará de ser inocuo.

**Dónde mirar:** `es_pedido_nuevo()` en `src/agente_catering/extraccion.py` exige *personas + (fecha
o comuna)*. Acá había fecha y comuna pero **no personas**, así que no calificó como pedido nuevo y
el router cayó en `modificar`. La hipótesis a verificar es si basta con aceptar *fecha + comuna* sin
personas cuando tampoco hay número de cotización al que referirse.
