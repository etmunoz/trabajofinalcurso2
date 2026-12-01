<!--encabezado-grupo-->
> **Archivo:** `respuestas/0001-separacion-desde-tarea2.md`
> **Objetivo:** Registro 0001 — salida: qué se hizo en la separación desde `tarea_2_curso_2`.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 1532 · **Última modificación:** 20261128 1532
<!--/encabezado-grupo-->

# Registro 0001 · Salida — Separación desde tarea_2_curso_2

**Fecha:** 2026-11-28 · **Repo:** `github.com/etmunoz/trabajofinalcurso2` (privado).

## 0. Resumen

Se creó la **instancia aislada** del Trabajo Final ("Catering Sabores de Chile") partiendo de
`tarea_2_curso_2`: repo privado, clon con **copia selectiva** (solo lo que se usará), secretos locales,
documentación refactorizada, guía de despliegue en la VPS y bitácora iniciada. **No se construyó** el
caso catering (queda en el [`PLAN.md`](../PLAN.md) para el chat de construcción).

## 1. Repositorio

- Repo privado **`etmunoz/trabajofinalcurso2`** creado vía la API de GitHub usando la credencial de git
  ya guardada en el llavero (gh no estaba instalado). `origin` configurado; 3 commits empujados a `main`.

## 2. Copia selectiva (solo lo que usaremos)

- **Clon** de `tarea_2_curso_2` (sin `.git`, `.venv`, `logs/`, bitácora/evidencias de t2, PDF de t2).
- **Agentes conservados (4):** `meteorologia`, `cocinachilena`, `administrador`, `meteo_mcp`.
- **Podados (5):** `bioinformatica`, `machinelearning`, `mlbioinformatica`, `viajes`, `reiki` (de este
  último se conservó el módulo **RAG**, hoy en `src/rag/`).
- **Infra conservada:** coordinador (`a2a.py`/`catalogo.py`), gateway, web/voz, correo, monitor, memoria,
  config, `src/integraciones/mcp_langchain.py` (MCP), `src/rag/` (Redis).

## 3. Secretos

- Se copiaron `.env` y `CREDENCIALES.txt` de `tarea_2_curso_2` (claves/usuarios/api keys) → **locales**,
  **gitignored**, nunca al repo. El `config.sqlite` de t2 no tenía claves (todo está en `.env`).

## 4. Decisiones de aislamiento (fijadas en el PLAN)

- **URLs:** `sabores.etmk.cl` (web/chat/voz) y `monitorsabores.etmk.cl` (monitor).
- **Puertos (verificados libres en el server, contra t2c2 y recetario):** langgraph **2027**, gateway
  **8820**, web **8821**, monitor **8822**.
- **Servicios systemd:** `tfc2-*`; EnvironmentFile `/etc/tfc2.env`.
- **PostgreSQL:** instancia **COMPARTIDA con producción** → rol/base **dedicados `tfc2`**, sin tocar lo
  ajeno. **Sin SQLite** en el sistema final; InMem como fallback.
- **Redis:** el del server (compartido), con **índice propio** (`tfc2_catering_rag`).

## 5. Documentación refactorizada

- Reescritos a la realidad del proyecto: `README.md`, `LEAME.txt`, `AGENTS.md`, `CONVENCIONES.md`,
  `ARQUITECTURA.txt`, `docs/ARQUITECTURA.md`, `docs/MEJORAS_FUTURAS.md`,
  `docs/decisiones/ADR-0001-memoria-corto-plazo.md`, `docs/APRENDIZAJES.md`. Lo aún no construido quedó
  marcado como **PLANIFICADO**. Se quitaron las referencias obsoletas (t2c2, puertos viejos, agentes
  podados como activos, tie-ins "del antiguo reiki").

## 6. Guía de despliegue en la VPS

- `deploy/GUIA-DESPLIEGUE-VPS.md`: cómo crear todo en la VPS (rol/base PostgreSQL `tfc2`, Redis índice
  propio, `/etc/tfc2.env`, servicios systemd, URLs y redirecciones ISPConfig, usuarios y roles, SSL +
  Force-HTTPS + HSTS, verificación, egress).
- Artefactos: 5 units `tfc2-*` (puertos 2027/8820/8821/8822), `deploy/tfc2.env.example`,
  `deploy/deploy_local_a_vps.sh` (destino `trabajofinalcurso2/`). Se eliminaron los `t2c2-*` heredados.

## 7. Bitácora iniciada

- `prompts_ejecutados/`, `respuestas/`, `evidencias/` con este registro 0001.

## 8. Estado y pendiente (para el chat de construcción, ver PLAN §3/§8 y dudas D1–D8)

- **Clon en transición:** `langgraph.json`/`fichas.py`/`catalogo` aún listan los 5 agentes podados →
  rewiring pendiente.
- **Construir:** `agente_catering` (router+worker ReAct), 3 cocinas en el catálogo, reglas de clima,
  migración de la persistencia a **PostgreSQL** (incluye el **costeo de ingredientes**), RAG/GraphRAG,
  MCP Mendoza, memoria, control humano (`interrupt`), registro `ejecuciones`.
- **Decisiones abiertas:** D1–D8 del PLAN.
