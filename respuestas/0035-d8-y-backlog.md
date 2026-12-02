<!--encabezado-grupo-->
> **Archivo:** `respuestas/0035-d8-y-backlog.md`  
> **Objetivo:** Resultado: D8 cerrada, la contaminación de la base ajena medida, y el backlog legible.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Salida 0035 — D8, la base ajena, y un backlog que había dejado de servir

## 1 · D8 estaba abierta de verdad, y había costado

El PR #1 entregó la guía y el script el 2026-11-28. **El script nunca se corrió.** Cinco días
después el `.env` del Mac seguía siendo el de `tarea_2_curso_2`:

```
PG_DSN = postgresql://t2c2:<clave>@localhost:5432/t2c2     <== rol y base de tarea_2
A2A_BASE = :2025 · 9 agentes (con los 5 podados) · puertos 8796/8797/8798
```

Se corrió `bash deploy/localizar_env_mac.sh` (con respaldo previo del archivo). Quedó en el
aislamiento `tfc2`, y **los cinco secretos intactos** — el script no los toca ni los imprime.

## 2 · Lo que escribí en la base de otro proyecto

**No lo detectó ninguna regla ni ninguna prueba.** Se notó porque, demostrando la traza, filas
escritas en un proceso aparecieron en **otro proceso distinto** — y con InMem eso es imposible.

```
TABLA            FILAS   DE HOY   VEREDICTO
ejecuciones          9       9    TODO MIO
pasos              215     215    TODO MIO
externos           134     134    TODO MIO
auditoria            6       6    TODO MIO
accesos              2       0    previa, NO mia
conversaciones       4       0    previa, NO mia
despachos            3       0    previa, NO mia
```

**No se pisó ningún dato ajeno**, y no por cuidado sino por suerte: las cuatro tablas con filas
mías son de **este** proyecto, y `tarea_2` no las tiene. Lo que sí quedó contaminado es el
**esquema** de su base: cuatro tablas que no deberían estar ahí, con ~364 filas inertes que su
código nunca consulta.

`recetas` (40), `ingredientes` (70), `receta_items` (238) y `perfiles` (1) **no tienen columna
`ts`** y no son de hoy: quedan para que el PM decida, porque solo él sabe si `tarea_2` tenía su
propio catálogo con esos nombres.

**La limpieza NO se hizo**: borrar en la base de otro proyecto es exactamente lo que el Anexo D
manda preguntar antes. Propuesta en §5.

## 3 · La durabilidad: estaba hecha, mal escrita

El PM preguntó *"¿no era que habíamos pasado la durabilidad a PostgreSQL?"*. **Sí**, y la confusión
era mía: el ítem decía *"evaluar si se justifica"*, que se lee como hueco sin resolver.

Son dos cosas. **Los hilos del agente principal** —donde vive la cotización— están en PostgreSQL
con `PostgresSaver`, verificado con un reinicio real (registro 0019). **Los hilos propios de los
cuatro especialistas** están en memoria, porque un grafo de `langgraph.json` no puede compilar con
checkpointer propio.

Y eso **no tiene efecto**, porque el sistema nunca reanuda un hilo de especialista: cada delegación
abre un contexto nuevo (`a2a.nuevo_context_id()`). Hacerlos durables protegería algo que nadie usa.

El ítem ahora dice la respuesta, el por qué, y **cuándo habría que volver a mirarlo**.

## 4 · El backlog había dejado de servir

Cuatro preguntas seguidas sobre el mismo documento son el síntoma. El problema no era ningún ítem:
era que el documento **mezclaba tres cosas sin distinguirlas**.

Ahora cada ítem lleva su naturaleza:

| Marca | Qué es | Qué hacer |
|---|---|---|
| ⬜ **PENDIENTE** | no hecho | tomarlo o descartarlo |
| ✅ **CERRADA** | decisión con su por qué | leerla, no reabrirla |
| 📌 **REGLA** | restricción permanente | cumplirla |

Y arriba, una tabla de **lo que ya está cerrado** con su dónde, que es lo que el PM pidió para que
no se olvide.

**Dos ítems estaban resueltos y listados como pendientes:** la durabilidad (§D.1) y los dos campos
de clima `precipitation_probability_max`/`wind_speed_10m_max` (§D.3) — que `openmeteo.py` ya pide y
las reglas **C2** y **C6** ya usan.

**Las ocho decisiones D1–D8 quedaron cerradas**, así que el título de §C dejó de decir "abiertas".

**La convención nueva, que es el arreglo de fondo:** un ítem no se escribe como pregunta sin fecha
ni dueño. Cuando la evaluación se hace, se escribe la respuesta **aunque sea "no se hace"**.

## 5 · Lo que falta, y necesita tu palabra

**La limpieza de la base `t2c2`.** Lo mínimo y reversible: borrar las **cuatro tablas** que son de
este proyecto y contienen **solo** filas de hoy.

```sql
DROP TABLE IF EXISTS pasos, externos, auditoria, ejecuciones, cotizaciones, _ping;
```

Ninguna es de `tarea_2` ni su código las consulta. **No se ejecutó**: es la base de otro proyecto
(Anexo D). Si el PM prefiere no tocar nada, quedan inertes y no molestan a nadie.

**Verificado, ya no hay nada que decidir sobre el contenido.** El PM pidió revisarlo en vez de
preguntar, y la respuesta es conclusiva: `recetas`/`ingredientes`/`receta_items` **son de este
proyecto**.

```
semilla de src/catalogo/datos.py  ->  chilena 20 · peruana 10 · china 10  = 40
tabla recetas en t2c2             ->  chilena 20 · peruana 10 · china 10  = 40
```

Coincidencia exacta, con **nuestro** esquema: `sensible_calor` existe solo para la regla **C4** de
este proyecto, y `tarea_2` tenía únicamente `agente_cocinachilena`, no tres cocinas. Y la prueba
más fuerte: si `tarea_2` hubiera tenido su propia tabla `recetas`, nuestro
`CREATE TABLE IF NOT EXISTS` no la habría cambiado y los `INSERT` habrían fallado por columnas
inexistentes. Que el esquema sea el nuestro significa que **la tabla la creamos nosotros**.

**Cero datos ajenos tocados.** Lo de ellos —`accesos`, `conversaciones`, `despachos`, `perfiles`,
10 filas del 2026-11-28— quedó intacto.

**Decisión del PM (2026-12-02):** *"lo revisaremos al final. No quiero correr riesgos ahora."* La
limpieza queda como pendiente **con dueño y fecha** en `MEJORAS_FUTURAS` §D.2b, que es justo la
convención que este mismo registro establece.

**Pendiente menor:** crear la base local para desarrollo, si se quiere PostgreSQL en el Mac:
`createdb -h 127.0.0.1 tfc2 && psql -h 127.0.0.1 -d postgres -c 'CREATE ROLE tfc2 LOGIN;'`. Sin
eso el almacén local cae a InMem, que es el fallback por diseño y alcanza para desarrollar.

## 6 · Y en medio, un secreto a punto de commitearse

Al intentar el commit, el hook `pre-commit` lo frenó:

```
✋ pre-commit: posible secreto en el cambio:
   11:+GOOGLE_API_KEY=AQ.Ab8RN6...
```

**La causa es un defecto del script que yo mismo entregué en el PR #1.**
`deploy/localizar_env_mac.sh` guardaba su respaldo como `.env.bak.<fecha>` **dentro del repo**, con
todos los secretos, y `.gitignore` solo cubría `.env`. Un `git add -A` lo stageaba.

Entre eso y una clave publicada había **una sola** barrera: el hook. Arreglado en tres capas, para
que no dependa de una:

1. **El script escribe el respaldo fuera del repo** (`$TMPDIR`), que es donde tiene que estar.
2. **`.gitignore` cubre `.env.bak*` y `.env.*.bak`**, por si alguna corrida anterior dejó uno dentro.
3. El hook sigue ahí como última red.

> ⚠️ **Para el PM:** la clave **no se commiteó ni se publicó**, pero el hook la imprimió en la
> terminal y por lo tanto quedó en el historial de esta conversación. Si querés ser estricto,
> **rotá `GOOGLE_API_KEY`** en Google AI Studio y actualizala en el `.env` del Mac y en
> `/etc/tfc2.env`. No es urgente —nadie más vio esa terminal— pero es lo correcto.

## 6c · La fecha del encabezado, que mentía en nueve archivos

El PM lo vio leyendo el documento: `MEJORAS_FUTURAS.md` decía *"Última modificación: 20261201"*
después de que yo lo editara el 02. Revisados todos los archivos tocados hoy: **nueve** declaraban
el 28-nov o el 01-dic.

**No fue descuido aislado: nada lo verificaba.** El chequeo de §4.1 valida que los **6 campos
estén**, no que la fecha sea cierta — y esa fecha se escribe a mano. Las reglas lo tenían anotado
como hueco conocido (*"nada sella la fecha… puede mentir"*), y así se quedó.

Cerrado: `tools/aplicar_encabezados.py --check --staged` —el modo del hook `pre-commit`— ahora
**frena el commit si un archivo del commit no dice hoy**. Va solo en `--staged`, no en el barrido
completo: si el archivo está en el commit se está modificando hoy, y ahí la regla es exacta; sobre
la bitácora cerrada sería absurda.

Lo primero que cazó fue **el propio archivo de la herramienta**, cuya fecha yo acababa de dejar
vieja al editarlo. Y verificado al revés: con una fecha vieja a propósito en `PLAN.md`, el chequeo
la reporta y bloquea.

> Un encabezado que miente sobre su propia fecha es **peor** que no tenerlo, porque invita a
> confiar en él.

## 6b · Nivel de estado (reglas §7)

**3/3** para D8 y para el backlog: el `.env` está verificado (`backend` y base comprobados) y la
documentación está al día. El defecto del respaldo está arreglado en tres capas y comprobado con
`git check-ignore`.

**La limpieza de `t2c2` queda 0/3, declarada y sin ejecutar** — necesita tu palabra.
