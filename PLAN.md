<!--encabezado-grupo-->
> **Archivo:** `PLAN.md`
> **Objetivo:** Plan de la separación aislada para la **Tarea Final · Curso 2** ("Catering Sabores de Chile").
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 · **Última modificación:** 20261203
<!--/encabezado-grupo-->

# PLAN — Trabajo Final Curso 2 ("Catering Sabores de Chile")

> **Estado del sistema al 2026-12-03: desplegado y operativo.** Lo de abajo son las decisiones de
> aislamiento y despliegue, que **se cumplieron**; el estado capacidad por capacidad está en
> [`evidencias/entrega/EVIDENCIAS.md`](evidencias/entrega/EVIDENCIAS.md) §Estado operativo. El
> **canal de voz**, que era lo único sin evidencia, quedó grabado el 2026-12-02
> ([registro 0039](evidencias/0039-canal-de-voz/EVIDENCIAS.md)). Lo que sigue sin funcionar es uno
> solo: el **MCP de Meteosource**, por su clave rechazada — y el camino MCP está cubierto por el
> servidor propio (ADR-0002).
>
> **Estado (2026-11-28 18:30):** este documento fija las **decisiones de aislamiento y despliegue**, y
> se mantiene como registro de ellas. Ya **ejecutado**: el rewiring (§3) y la migración de persistencia
> (§5), más el despliegue aislado (§6) con un **cuarto servicio** no previsto aquí, la app de
> administración (`tfc2-admin`, `:8823`, `administrasabores.etmk.cl`). **2026-11-30:** `agente_catering`
> y el caso de catering implementados en la rama `feat/agente-catering` (D1, D2, D3, D5 y D7 resueltas;
> ver `docs/MEJORAS_FUTURAS.md` §C); falta el deploy del PM. El avance vivo se sigue en [`ROADMAP.md`](ROADMAP.md); las dudas abiertas, en
> [`docs/MEJORAS_FUTURAS.md`](docs/MEJORAS_FUTURAS.md) §C.
>
> **Diseño del caso:** ver [`docs/PROPUESTA.txt`](docs/PROPUESTA.txt) (v3, acordada con el grupo) y la
> pauta en [`docs/Pauta_tarea_final_Curso_2.pdf`](docs/Pauta_tarea_final_Curso_2.pdf). Este PLAN **no
> reemplaza** la propuesta: la toma como fuente del diseño y fija cómo aislar y desplegar el proyecto.

## 0. Resumen

- **Qué es:** sistema multiagente A2A para **cotizar catering** (3 cocinas: chilena, peruana, china),
  con logística según **clima**, delegación **A2A** a `meteorologia`, y ampliaciones (GraphRAG, RAG,
  MCP, memoria, control humano) para apuntar a **7,0**.
- **De dónde parte:** copia de `tarea_2_curso_2`, **conservando toda la arquitectura** y dejando
  **4 agentes** (meteorologia + cocinachilena + administrador + meteo_mcp) + el nuevo **`agente_catering`**
  (router **+** worker, que es lo que exige la pauta).
- **Aislamiento total** (puertos, servicios, URLs, índice Redis, rol/base) **salvo** las instancias
  **compartidas** de PostgreSQL y Redis (son de producción de otros proyectos → máximo cuidado).
- **Sin SQLite:** toda la persistencia va a **PostgreSQL** (rol/base dedicados) con **InMem** como
  respaldo (tolerancia). Nada de `*.sqlite` en el sistema final.

## 1. Decisiones FIJAS (confirmadas por el usuario)

| # | Decisión | Valor |
|---|---|---|
| 1 | Repo | **`etmunoz/trabajofinalcurso2`** (privado), clon local en `proyectos/trabajofinalcurso2` |
| 2 | Sitio web (chat+voz) | **`sabores.etmk.cl`** |
| 3 | Monitor | **`monitorsabores.etmk.cl`** |
| 3b | Administración (añadido después) | **`administrasabores.etmk.cl`** |
| 4 | Puertos (127.0.0.1) | **langgraph 2027 · gateway API 8820 · web 8821 · monitor 8822 · admin 8823** (libres, verificados en el server) |
| 5 | Agentes conservados | `meteorologia`, `cocinachilena`, `administrador`, `meteo_mcp` + **nuevo** `agente_catering` |
| 6 | Infra conservada | `src/rag/` (RAG, Redis), `src/integraciones/mcp_langchain.py` (MCP), coordinador, api, canales, memoria, config |
| 7 | Despliegue | **Aislado nuevo** en la VPS (servicios propios, no toca `t2c2-*` ni `recetario-*`) |
| 8 | Persistencia | **TODO PostgreSQL** (sin SQLite) + **InMem** fallback |
| 9 | PostgreSQL | Instancia **COMPARTIDA (producción)** → **rol/base dedicados**, sin tocar lo de otros |
| 10 | Redis | El **Redis del usuario** (VPS, compartido) → **índice propio** (namespace aislado) |
| 11 | RAG / MCP / Redis | **Se usan** (RAG documental + GraphRAG; MCP para clima de Mendoza; Redis como vector store) |

### Verificación de puertos (hecha en el server, `ss -ltn`)
Ocupados relevantes: `2024, 2025` (langgraph), `8080, 8081, 8790, 8793–8799, 8801`, `5432` (pg),
`6379` (redis), `3306` (mysql), `7444/7687` (Neo4j), `11211` (memcached). **Reservados** por recetario
(aún sin desplegar): `2026, 8810–8812`. → El bloque **2027 / 8820 / 8821 / 8822** está **libre** y no
colisiona con nada.

## 2. Qué se copió y qué se dejó fuera (estado del clon)

**Copiado (lo que usaremos):** `src/` (coordinador, api, canales, config, memoria, integraciones,
fichas.py), los 4 agentes conservados (meteorologia, cocinachilena, administrador, meteo_mcp),
`src/rag/` (generalizado del recetario), `tools/` (menos la de reiki), `tests/` (los no ligados a
agentes podados), `deploy/`, `docs/`, raíz (pyproject, requirements, langgraph.json,
README/LEAME/AGENTS/CONVENCIONES/ARQUITECTURA, .gitignore, .env.example).

**Secretos (traídos aparte, gitignored, NUNCA al repo):** `.env` y `CREDENCIALES.txt` de tarea_2.
Nota: el `config.sqlite` de tarea_2 no tenía claves → **todas las claves están en `.env`**.

**Dejado fuera:** `.git/.venv/logs/` (stores sqlite de runtime), evidencias y bitácora de tarea_2, el
PDF del enunciado de tarea_2; agentes podados (bioinformatica, machinelearning, mlbioinformatica,
viajes, reiki) con sus tests/tools/data; `data/*.sqlite` y `data/reiki/`.

## 3. Rewiring · ✅ HECHO (Hito 1 del ROADMAP, 2026-11-28)

> **Estado:** cumplido. `langgraph.json` y `src/fichas.py` quedaron con los **4** agentes
> conservados, el default de `A2A_GRAFOS_LOCALES` corregido y la suite en verde
> (`pytest -q` → 191 passed, 10 skipped **el 2026-11-28**; hoy la suite va en **310**). Lo que sigue abierto de esta línea está en
> [`docs/MEJORAS_FUTURAS.md`](docs/MEJORAS_FUTURAS.md) §A. **El `.env` LOCAL ya se localizó**
> (duda D8, cerrada el 2026-12-02 con `bash deploy/localizar_env_mac.sh`): `A2A_BASE=:2027`, los 4
> agentes conservados, puertos `882x` y `PG_DSN` al rol/base `tfc2`. Guía:
> [`deploy/ENTORNO-LOCAL-MAC.md`](deploy/ENTORNO-LOCAL-MAC.md).

Lo que había que hacer (queda como registro de la decisión):
1. `langgraph.json` → dejar solo `meteorologia`, `cocinachilena`, `administrador`, `meteo_mcp`
   (+ `agente_catering` cuando exista). Hoy aún lista los 5 podados.
2. `src/fichas.py` → quitar las fichas de los 5 agentes podados.
3. `src/coordinador/catalogo.py` → default `A2A_GRAFOS_LOCALES` a los conservados.
4. Tests → quitar/ajustar los que dependían de agentes podados (p. ej. `test_tarea2.py` asume 9 fichas
   y usa viajes); dejar la suite verde.
5. `tools/` que referencian agentes podados (coordinador_web, evidencia_robustez, empaquetar_entrega):
   ajustar o retirar.

## 4. Arquitectura objetivo (resumen; el detalle está en la PROPUESTA)

- **`agente_catering` = router + worker (ReAct)**, el "agente principal" que pide la pauta. Clasifica
  la intención (cotizar/modificar/consultar/confirmar/fuera_alcance) **y ejecuta** con sus herramientas
  (costear, reglas de clima, logística, RAG, GraphRAG). En un flujo **delega por A2A** a `meteorologia`.
- **Especialistas** (grafos A2A locales en `langgraph dev`): `meteorologia` (clima real de Chile),
  `meteo_mcp` (clima mundial vía MCP, p. ej. Mendoza), `cocinachilena` (catálogo), `administrador`
  (ver duda D3).
- **Reutiliza** del coordinador: `src/coordinador/a2a.py` (cliente A2A) y `catalogo.py`, más
  guardrails, gateway (`src/api/app.py`, X-API-Key), canal web+voz, correo y monitor.

> **Tensión checkpointer (DECISIÓN D1):** la pauta pide ReAct con parada explícita + `interrupt()` para
> la aprobación humana → **requiere checkpointer**. Pero un grafo de `langgraph.json` **no** puede
> compilar con checkpointer propio (tumba a `langgraph-api`). → Recomendación: `agente_catering` vive
> en la **capa FastAPI** (como hoy el coordinador), con **PostgresSaver** (habilita ReAct durable +
> interrupt + memoria). Los especialistas siguen como grafos A2A **sin** checkpointer.

## 5. Persistencia — TODO a PostgreSQL (sin SQLite) + InMem fallback

- **Hilos/contexto de los agentes** (checkpointer del principal): `PostgresSaver` (ADR-0001) →
  `InMemorySaver` si Postgres falla. **Instancia compartida de producción** → `timeout` corto, rol/base
  propios, y **no** tocar DBs ajenas.
- **Store de la app** (conversaciones, allowlist, despachos, accesos, eventos, perfiles **y la tabla
  nueva `ejecuciones`**): migrar `src/memoria/bd.py` de SQLite a **psycopg** con fallback InMem.
  *Se puede reutilizar el `src/memoria/bd.py` Postgres+InMem ya hecho en el recetario como base (D4).*
- **Catálogo de recetas:** hoy `bd_recetas.py` usa SQLite → migrar a PostgreSQL (seed en Python, se
  carga a PG). Sin `data/*.sqlite`.
- **Config y usuarios (login):** mover a PostgreSQL (sin SQLite). Cuentas se siembran de
  `WEB_USUARIOS`/`CLAVE_INICIAL`.
- **Rol/base dedicados** en la instancia compartida:
  ```bash
  sudo -u postgres psql -c "CREATE ROLE tfc2 LOGIN PASSWORD 'rotar';"
  sudo -u postgres psql -c "CREATE DATABASE tfc2 OWNER tfc2;"
  # PG_DSN=postgresql://tfc2:<clave>@localhost:5432/tfc2
  ```
- **Redis (RAG):** el Redis del usuario (VPS, compartido) con **índice propio** p. ej.
  `tfc2_catering_rag`. GraphRAG puede ir en Postgres/networkx o Neo4j (ver duda D5).

## 6. Despliegue aislado (propuesto; confirmar nombres en D6)

| Servicio | Puerto | Rol |
|---|---|---|
| `tfc2-langgraph` | 2027 | `langgraph dev` con los agentes (A2A) |
| `tfc2-api` | 8820 | Gateway FastAPI (X-API-Key) |
| `tfc2-web` | 8821 | BFF chat + voz (login) |
| `tfc2-monitor` | 8822 | Visor de observabilidad: tabla `ejecuciones`, trazas, lentitud y auditoría. **Observa, no acciona** |
| `tfc2-fichas` | — | Vigilante de agent cards |

- `EnvironmentFile=/etc/tfc2.env` (root:client1 640). Plantilla `deploy/tfc2.env.example`.
- ISPConfig: `sabores.etmk.cl` → proxy a `:8821`; `monitorsabores.etmk.cl` → proxy a `:8822`.
  SSL Let's Encrypt + Force-HTTPS + HSTS. Backend solo en 127.0.0.1.
- `deploy/deploy_local_a_vps.sh` con destino `trabajofinalcurso2/` y reinicio de `tfc2-*`.

## 7. Mapeo pauta → base y ampliaciones (de la PROPUESTA §6–§8)

- **Base (3,0):** router+worker ReAct (`agente_catering`), A2A a `meteorologia`, seguridad (API_KEY +
  roles + bloqueos L7–L9), resiliencia (fallback de modelo + réplica local + C7), despliegue + registro
  `ejecuciones`.
- **Ampliaciones (+3,0):** GraphRAG (+1,0), RAG documental (+0,5), MCP Mendoza (+0,5), memoria
  persistente (+0,5), control/eval con `interrupt()` + casos versionados (+0,5); reserva observabilidad.

## 8. Fases de construcción (para el chat de construcción)

1. **Rewiring** del clon (§3) y ampliar catálogo a 3 cocinas (sin SQLite → PG).
2. **`agente_catering`**: router + extraer_datos + validar_limites + ReAct (parada P1–P4) + flujo_consulta.
3. **A2A**: `consultar_clima_evento` → `meteorologia` (mapa comuna→ciudad) + reglas C1–C8.
4. **Seguridad/fallos**: roles, flujo_pedido (L7–L9, `interrupt`), `with_fallbacks` de modelo, timeout.
5. **Despliegue aislado**: servicios `tfc2-*`, `/etc/tfc2.env`, rol/base PG, sitios, registro.
6. **Ampliaciones**: GraphRAG → RAG → MCP → memoria → control/eval → (reserva).

## 9. DUDAS / DECISIONES ABIERTAS (para revisar)

- **D1 · `agente_catering` ¿en capa FastAPI (con PostgresSaver) o grafo langgraph.json (sin
  checkpointer)?** Rec: **FastAPI** (habilita ReAct durable + `interrupt` + memoria). [ver §4]
- **D2 · El `coordinador` actual (solo-rutea): ¿se retira como entrada y se reutiliza su `a2a.py`/
  `catalogo.py` dentro de `agente_catering`?** Rec: **sí** (reutilizar cliente A2A; la entrada del
  gateway pasa a `agente_catering`).
- **D3 · ¿Conservamos `agente_administrador` o lo absorbe `agente_catering`** (recepción = intención
  `fuera_alcance`/ayuda)? Rec: **absorber** y quitar el agente (menos piezas), salvo que lo quieras aparte.
- **D4 · Store a Postgres: ¿reutilizamos el `src/memoria/bd.py` Postgres+InMem del recetario** como base
  para migrar? Rec: **sí**.
- **D5 · GraphRAG: ¿backend?** Opciones: (a) **networkx/Postgres** (aislado, simple), (b) el **Neo4j**
  que ya corre en la VPS (`7687`) — pero sería otra dependencia compartida. Rec: **(a)** por aislamiento.
- **D6 · Nombres de aislamiento:** servicios `tfc2-*` (vs `sabores-*`), `/etc/tfc2.env`, rol/base PG
  `tfc2`, índice Redis `tfc2_catering_rag`. ¿Confirmas o prefieres la marca `sabores`?
- **D7 · Usuarios:** no se copió `usuarios.sqlite` (sin SQLite); las cuentas se **recrean** de
  `WEB_USUARIOS`/`CLAVE_INICIAL`. ¿OK, o quieres migrar los hashes actuales a Postgres?
- **D8 · `.env` copiado es de tarea_2** ✅ **RESUELTA el 2026-12-02**: el PM confirmó el ajuste y se
  aplicó con `bash deploy/localizar_env_mac.sh` — puertos `882x`, DSN y índice a `tfc2`, los 4
  agentes conservados, secretos intactos. ~~¿Confirmas ese ajuste?~~

## 10. Secretos

- `.env` y `CREDENCIALES.txt`: **locales**, gitignored, **nunca** al repo, nunca a las evidencias.
- En la VPS: `/etc/tfc2.env` (640, root:client1). Rotar `PG_DSN`/claves propias del proyecto.
- Credenciales de prueba para el docente: por correo directo, como pide la pauta.
