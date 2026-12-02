<!--encabezado-grupo-->
> **Archivo:** `docs/decisiones/ADR-0001-memoria-corto-plazo.md`  
> **Objetivo:** Decisión de arquitectura — memoria de corto plazo del agente de la capa FastAPI (checkpointer)  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261119 1030 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# ADR-0001 · Memoria de corto plazo del agente de la capa FastAPI (checkpointer)

- **Estado:** ACEPTADA · heredada de `tarea_2_curso_2` y **reafirmada** para el Trabajo Final. En este
  proyecto el checkpointer pasa a ser **PRIMARIO** (PostgreSQL), no opcional — ver
  [§ Decisión](#decisión) y [§ Tolerancia total](#tolerancia-total-postgresql-primario--inmemory-fallback).
- **Contexto:** el proyecto deriva de `tarea_2_curso_2`, donde esta decisión se tomó e implementó (la
  matriz de versiones y las incompatibilidades de abajo se comprobaron ahí y siguen vigentes).

## Contexto

> **Estado al 2026-12-01:** el `agente_catering` **ya existe y está operativo**, en la capa FastAPI
> con `PostgresSaver`, tal como esta decisión previó. La decisión **se mantiene vigente** y se
> verificó en producción: una cotización sobrevivió a un reinicio real de servicios y aceptó una
> modificación (registro 0019). El texto de abajo es el **contexto al momento de decidir** y se
> deja como se escribió.

El **agente que corre en la capa FastAPI** (entonces el `coordinador` heredado dentro de `tfc2-api`;
después el **`agente_catering`**, por la decisión D1 del PLAN) necesita **memoria de corto plazo**
del hilo de conversación: para seguimientos (`"¿y en Santiago?"`), para retomar una cotización en el
mismo hilo tras un reinicio, y —en el caso de catering— para la **aprobación humana** con `interrupt()`,
que **exige** un checkpointer durable.

> Nota: los **agentes especialistas** (`meteorologia`, `meteo_mcp`, `cocinachilena`, `administrador`)
> corren bajo `langgraph dev` (`langgraph-api`), que tiene su **propia** persistencia de hilos (en
> memoria, runtime `inmem`). Esta decisión aplica SOLO al grafo de la capa FastAPI, que no usa ese
> runtime. Un grafo registrado en `langgraph.json` **no** puede compilar con un checkpointer propio
> (tumba a `langgraph-api`): por eso el agente principal vivirá en FastAPI y no como grafo A2A.

## Opción evaluada y DESCARTADA — `SqliteSaver` de LangGraph

Checkpointer persistente nativo (`langgraph.checkpoint.sqlite.SqliteSaver`). **No se puede usar con
nuestra versión de LangGraph.**

**Matriz de versiones comprobada (VPS, heredada de `tarea_2_curso_2`):**

| Paquete | Versión |
|---|---|
| langgraph | **1.2.20** |
| langgraph-checkpoint | **4.3.1** |
| langgraph-api | 0.17.1 |
| langgraph-sdk | 0.4.14 |
| langgraph-cli | 0.4.42 |
| langgraph-swarm | 0.1.0 |

**Incompatibilidad comprobada:** `langgraph-checkpoint-sqlite` (último, 2.0.11) **pinnea
`langgraph-checkpoint` 2.x**, una línea **anterior** a la 4.3.1 que requiere nuestro `langgraph` 1.2.
Al intentar instalarlo, `uv` **degradó** `langgraph-checkpoint 4.3.1 → 2.1.2` (rompería el runtime):

```
+ aiosqlite==0.22.1
- langgraph-checkpoint==4.3.1
+ langgraph-checkpoint==2.1.2
+ langgraph-checkpoint-sqlite==2.0.11
+ sqlite-vec==0.1.9
```

Se **revirtió de inmediato** (`langgraph-checkpoint 2.1.2 → 4.3.1`) y se verificó el runtime sano
(`/salud` = 200).

**¿Y subir LangGraph a 2.x para habilitarlo?** Descartado: tocaría **todo el runtime A2A**
(`langgraph-api`/`langgraph dev` que sirve los agentes, `langgraph-cli`, `langgraph-sdk`,
`langgraph-swarm`). Es una migración mayor, deliberada y que exige re-probar todo el sistema; no se
justifica solo por el checkpointer. **Evaluado y cerrado el 2026-12-02**: el sistema nunca reanuda
un hilo de especialista —cada delegación abre un contexto nuevo con `a2a.nuevo_context_id()`—, así
que la durabilidad de esos hilos protegería algo que nadie usa. El detalle, con el cuándo habría que
volver a mirarlo, está en [`MEJORAS_FUTURAS.md`](../MEJORAS_FUTURAS.md) §D.

## Decisión

**`PostgresSaver` como checkpointer PRIMARIO**, con **`InMemorySaver` como fallback** ante cualquier
fallo de PostgreSQL. Un **dry-run** (heredado de `tarea_2_curso_2`) mostró que
`langgraph-checkpoint-postgres` (3.2.x) **sí es compatible** con nuestro `langgraph-checkpoint` 4.3.1
(0 downgrades), a diferencia del de SQLite. La dependencia `langgraph-checkpoint-postgres>=3.2,<4` queda
en `requirements.txt`.

Implementado en `src/coordinador/graph.py::_checkpointer()` (patrón que **se reutilizará** en
`agente_catering`):

- `PG_DSN` definido y alcanzable → `PostgresSaver(ConnectionPool(..., timeout=5))` + `.setup()`
  (crea las tablas, idempotente) → etiqueta `postgres`.
- Sin `PG_DSN`, o PostgreSQL caído / credencial mala → `InMemorySaver` → etiqueta `memoria`. El
  `timeout=5` del pool hace que el fallback sea rápido y el arranque del gateway nunca se cuelgue.

Como **defensa en profundidad** adicional del seguimiento, el `agente_previo` del turno anterior se lee
del store de la app (`ultimo_agente(sesion)`), de modo que aunque el checkpointer fuera volátil, el
seguimiento corto no se corta.

## Tolerancia total: PostgreSQL PRIMARIO + InMemory fallback

En este proyecto, **PostgreSQL NO es opcional**: es el **hogar de la memoria durable** (y, por objetivo
del PLAN, de **toda** la persistencia). `InMemorySaver` es **solo la red de seguridad** cuando la
conexión a PostgreSQL falla. Ese patrón "primario + fallback volátil" = **tolerancia total**: el
servicio nunca se cae por una caída de la BD, y el estado del hilo sobrevive reinicios cuando PostgreSQL
está.

**Base/rol dedicados — instancia COMPARTIDA de producción:** rol `tfc2` + base `tfc2`. El `PG_DSN`
(`postgresql://tfc2:***@localhost:5432/tfc2`) se guarda en `/etc/tfc2.env` (nunca en el chat ni en el
repo). La instancia de PostgreSQL es **compartida con otros proyectos en producción** → máximo cuidado:
solo `CREATE ROLE`/`CREATE DATABASE` propios, `timeout` corto, y **nunca** instalar ni reconfigurar la
instancia ni tocar DBs ajenas.

## Consecuencias

- ✅ Con `PG_DSN`, el estado completo del hilo del agente de la capa FastAPI **sobrevive reinicios** del
  gateway (`tfc2-api`), y queda habilitado el `interrupt()` durable para la aprobación humana.
- ✅ Degrada con gracia: sin PostgreSQL, el sistema sigue funcionando con `InMemorySaver`.
- ✅ Coherente con el objetivo de persistencia del proyecto: **todo en PostgreSQL + InMem, sin SQLite**.
- 🔁 **Cuándo revisar:** al construir `agente_catering` (mover este checkpointer a su grafo FastAPI) y al
  migrar el resto del store (conversaciones, allowlist, `ejecuciones`, catálogo, usuarios) a PostgreSQL.

## Qué usamos, en una línea

**`PostgresSaver` PRIMARIO** (memoria durable del hilo; cae a `InMemorySaver` ante cualquier fallo de
PostgreSQL) **+** `agente_previo` desde el store como respaldo determinista del seguimiento = **memoria
de corto plazo durable con tolerancia total**, con rol/base `tfc2` sobre la instancia compartida.
