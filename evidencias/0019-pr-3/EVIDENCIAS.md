<!--encabezado-grupo-->
> **Archivo:** `evidencias/0019-pr-3/EVIDENCIAS.md`  
> **Objetivo:** Evidencia de la recepción §8.1 del PR #3: CI, suite, revisión de zona sensible y post-deploy.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261130 · **Última modificación:** 20261130
<!--/encabezado-grupo-->

# Evidencias 0019 — Recepción del PR #3

## Paso 2 · Verificación antes de mergear

```
CI «Pruebas (offline)»      ->  SUCCESS
CI «Escaneo de secretos»    ->  SUCCESS
suite en la rama            ->  241 passed, 10 skipped   (main venía de 191)
eval versionado offline     ->  26/26
paridad pyproject<->req     ->  OK (24 = 24)
conflicto con main          ->  ninguno (mergeable CLEAN)
archivos prohibidos         ->  ninguno (.env, CREDENCIALES.txt, *.sqlite)
SQLite en disco datos nuevos->  ninguno
```

## Paso 1 · Zona sensible, revisada con detalle

Toca gateway, `config/usuarios.py`, `memoria/checkpointer.py`, `coordinador/graph.py`, `deploy/` y las
dos plantillas de entorno. Lo que se comprobó leyendo el diff:

| Control | Cómo quedó |
|---|---|
| Acceso a los endpoints nuevos | todos con `dependencies=[Depends(verificar_api_key)]` |
| Aprobación de pedidos | `/aprobar` exige rol **supervisor** → `403` si no, y el pedido no cambia |
| Origen del rol | se resuelve **server-side** con `usuarios.rol_de()`, no se confía en la cabecera |
| Falla del control | `_rol()` cae a `vendedor` (mínimo privilegio), no a supervisor |
| Anti-IDOR | cotizaciones y ejecuciones: solo dueño o supervisor, y responde **404** (no 403) para no filtrar existencia |

**Riesgo residual anotado:** quien ya tenga la `API_KEY` y acceso a `127.0.0.1` puede forjar
`X-Usuario`. Es coherente con el modelo de amenaza declarado en reglas §9 (se asume confiable la red
local detrás del proxy); se deja escrito, no se descubre después.

## Paso 2 · Único hallazgo con acción (DoD §13)

Tres variables de entorno se leían en el código y **no estaban** en las plantillas:
`RAG_DOCS`, `GRAFO_PNG` y `QA_USUARIO`/`QA_CLAVE`. Corregido en `05fc600` dentro del mismo PR, antes
de mergear: van comentadas (las tres tienen default) y las de QA por **nombre**, nunca con valor.

Anotado y **no atribuido a este PR**: faltan los 6 campos del encabezado §4.1 en archivos de
`evidencias/` y `prompts_ejecutados/0017`. Es la ambigüedad conocida de §4.1 fuera de los `.py`; se
resuelve en el PR #4.

## Paso 3 · Merge

```
clasificación   ->  VERDE
merge commit    ->  2f31458175aa1dbdd0700b27184d1462f9c54bd8   (merge_method=merge)
main tras merge ->  241 passed, 10 skipped
```

## Despliegue

```
rsync (dry-run)  ->  189 entradas; 0 secretos y 0 bitácora coladas (verificado con grep)
rsync real       ->  OK
código en la VPS ->  src/agente_catering/ con sus 11 módulos
uv sync          ->  OK
imports con el entorno real de /etc/tfc2.env:
   src.agente_catering.graph · reglas · registro · aprobacion · src.memoria.checkpointer · src.api.app
   -> los 6 importan
```

Estado de los servicios **antes** del reinicio (código viejo aún en memoria):
`gateway /salud 200 · /agentes 401 · web 302 · monitor 401 · admin 401`.

## ⏳ Pendiente: reinicio y verificación en vivo

El reinicio **lo hace el PM** (`web6` no tiene sudo; reglas y APRENDIZAJES §0.4). Este PR **sí** trae
cambios de runtime, así que el reinicio es necesario para que el código nuevo entre en servicio:

```bash
sudo systemctl restart tfc2-langgraph tfc2-fichas tfc2-api tfc2-web tfc2-monitor tfc2-admin
```

Después se completa aquí: estado de los 5 servicios, `curl` 401/200 al gateway, una cotización
end-to-end con su `id_ejecucion` visible en el monitor, y el QA en vivo con
`QA_USUARIO=… QA_CLAVE=… uv run python tools/qa_entrega.py` (las credenciales las tiene el PM; no
pasan por aquí). Eso cierra también las columnas «En vivo» de `evidencias/entrega/EVIDENCIAS.md`.
