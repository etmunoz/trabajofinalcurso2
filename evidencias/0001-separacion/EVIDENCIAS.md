<!--encabezado-grupo-->
> **Archivo:** `evidencias/0001-separacion/EVIDENCIAS.md`
> **Objetivo:** Registro 0001 — evidencias de la separación desde `tarea_2_curso_2`.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 1532 · **Última modificación:** 20261128 1532
<!--/encabezado-grupo-->

# Registro 0001 · Evidencias — Separación desde tarea_2_curso_2

Capturado el 2026-11-28 (local, Mac). Comandos ejecutados en `proyectos/trabajofinalcurso2`.

## E1 · Repositorio creado y empujado

```
$ git remote get-url origin
https://github.com/etmunoz/trabajofinalcurso2.git

$ git log --oneline
414e262 docs: describir el RAG por su función de catering; reiki solo como nota de poda
7ab7cc2 docs+deploy(trabajo-final): refactor de todos los .md/.txt + guía de despliegue VPS + bitácora
0062944 clon(trabajo-final): base derivada de tarea_2_curso_2 + PLAN de la separación aislada
```
Repo **privado** (creado vía API de GitHub con la credencial del llavero; gh no estaba instalado).

## E2 · Copia selectiva de agentes (solo los que se usan)

```
$ ls -d src/agente_*
src/agente_administrador  src/agente_cocinachilena  src/agente_meteo_mcp  src/agente_meteorologia
```
Conservados 4 (+ infra `src/rag/`, `src/integraciones/mcp_langchain.py`); podados 5.

## E3 · Puertos verificados en el server (sin colisión)

`ss -ltn` en la VPS mostró ocupados (relevantes): `2024, 2025` (langgraph t2c2), `8080, 8081, 8790,
8793–8799, 8801`, `5432` (postgres), `6379` (redis), `3306` (mysql), `7444/7687` (Neo4j), `11211`.
Reservados por **recetario** (sin desplegar aún): `2026, 8810–8812`. Reservados por **t2c2**:
`2025, 8796, 8797, 8798`.
→ Bloque elegido **2027 / 8820 / 8821 / 8822**: libre contra el server en vivo, contra t2c2 y contra
recetario.

## E4 · Servicios systemd aislados

```
$ ls deploy/systemd/
tfc2-api.service  tfc2-fichas.service  tfc2-langgraph.service  tfc2-monitor.service  tfc2-web.service
```

## E5 · Secretos fuera de git

```
$ git check-ignore .env CREDENCIALES.txt
.env
CREDENCIALES.txt
```
(ambos presentes localmente, ignorados por git; nunca se versionan.)

## E6 · Documentación sin referencias obsoletas

`grep -rnE "t2c2|tarea2curso2|:2025|:8796|:8797|:8798" --include=*.md --include=*.txt` → sin coincidencias
reales (solo contexto histórico de poda/origen en el PLAN). Las menciones a Reiki quedan únicamente como
nota de poda; el RAG se describe por su función de catering.

## E7 · Estado en transición (declarado, no es un error)

`langgraph.json` todavía referencia los 5 agentes podados (rewiring pendiente, ver `PLAN.md` §3). Es el
punto de partida para el chat de construcción.
