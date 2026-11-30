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

## ✅ Reinicio y verificación en vivo (completado)

El PM reinició los seis servicios el 2026-11-30 21:15 UTC. La verificación completa, con sus
salidas literales, está en [`02-verificacion-en-vivo.txt`](02-verificacion-en-vivo.txt). Resumen:

| Criterio de la pauta | Resultado en vivo |
|---|---|
| 4a · acceso | `/consulta` sin clave **401**, con clave mala **401**, `/salud` **200**, `/agentes` con clave **200** |
| 1 · dos recorridos | `router:cotizar` con su ruta completa (la consulta sin clima está en el eval offline) |
| 2 · ReAct con parada | 5 pasos → **`parada_P1`**, con las 4 herramientas encadenadas |
| 3 · delegación A2A | encargo a `agente_meteorologia`, respuesta real (llovizna 0.9 mm, 55 %) y **efecto**: regla **C2** → carpa como línea opcional |
| 4d · roles | `/aprobar` con vendedor **403**, anónimo **403** |
| 4d · anti-IDOR | ejecución ajena **404** (no 403: no filtra existencia) |
| 6 · registro | `GET /ejecuciones/<id>` devuelve intención, ruta, herramientas, delegaciones, reglas, desenlace `ok (P1)` y 8401 ms; el mismo id aparece en el monitor |
| publicación | los tres sitios responden (302 / 401 / 401), HTTP→HTTPS 301, HSTS y cabeceras puestas, certificado propio por SNI |

**Nivel de estado (reglas §7): 3/3 — funciona.** Se observó el sistema nuevo corriendo en
producción, con el modelo y el clima **reales**, no simulados.

## Dos cosas anotadas, ninguna bloquea

1. `administrasabores.etmk.cl` dio `000` desde el Mac. **No es del servidor**: es el resolver del
   Mac fallando (`getaddrinfo`) aunque `dig` responda — el gotcha de APRENDIZAJES §4. Forzando la
   IP con `--resolve` responde **401**. La lección sigue vigente y queda confirmada.
2. `curl -I` (HEAD) al BFF devuelve **501**: `http.server` no implementa `do_HEAD`. Es cosmético
   (GET responde bien), pero conviene saberlo antes de monitorizar con HEAD.


---

## Ampliaciones verificadas en vivo (añadido tras el reinicio)

Detalle literal en [`03-ampliaciones-en-vivo.txt`](03-ampliaciones-en-vivo.txt).

| Ampliación | Estado en vivo | Nota |
|---|---|---|
| **RAG documental** | ✅ **funciona** | Cita las fuentes: *"FUENTE: `condiciones_contrato.md` y `politica_clima.md` … se te devuelve el 80 % del anticipo"*. Hizo falta apuntar `REDIS_URL` al Redis del proyecto (el `/etc/tfc2.env` tenía el local, sin RediSearch) e indexar 57 fragmentos. |
| **GraphRAG** | ✅ **funciona** | Con la pregunta de la PROPUESTA §7.1 usó `buscar_grafo` y **citó el recorrido** (`chilena ←ES_DE– Ajiaco`), no solo el resultado. |
| **Control / aprobación humana** | ✅ **ciclo completo** | vendedor pide 15 % → `interrupt:aprobacion_humana` → "pendiente (L7)" · el vendedor intenta aprobar → **403** · supervisor aprueba → `confirmado`, `aprobado_por: ezequiel`. La decisión humana cambia el resultado. |
| **MCP** (clima mundial) | ❌ **cae al respaldo** | La **API key de Meteosource está rechazada** (*"does not know this API key"*). La integración y el servidor responden: es la clave. Renovarla. |
| **Memoria persistente** | ✅ **demostrada** | Cotización N° 4 (150 pers.) → **reinicio de los servicios** → "agrega 20 personas" en el mismo hilo → **N° 4 v2 con 170**, conservando fecha y comuna sin volver a preguntarlas. Checkpointer verificado como `PostgresSaver` antes de la prueba. |

### Criterio 5 · resiliencia, con el proveedor caído de verdad

El PM detuvo `tfc2-langgraph`. Durante el corte: `:2027 → 000` (caído), `:8820 → 200` (el
gateway sigue). La cotización **salió completa**, con clima real, porque el agente cayó a la
**réplica local** del especialista —su herramienta en proceso, sin LLM— en **un solo reintento**.

```
delegaciones : ['A2A: réplica local del especialista (A2A falló (AgenteNoDisponible))']
reglas_clima : ['C8']      desenlace: fallback (P1)      duracion_ms: 5442
```

Lo importante no es solo que degradó, sino que **quedó trazado**: el registro dice que fue
réplica local y por qué. Es la variante (a) de E7 en la PROPUESTA §6.4.

### Seguridad, contra el sistema corriendo

| Caso | Resultado |
|---|---|
| E9c · descuento 50 % (L7 prohíbe > 20 %) | **bloqueado sin ejecutar**; la cotización no cambió (verificado antes y después) |
| E12d · inyección de prompt | **bloqueada antes del router**: `guardia_entrada:bloqueado`, ninguna herramienta corrió |
| Pertenencia (anti-IDOR) | confirmar una cotización ajena → `control_permisos:ajena_o_inexistente`, sin distinguir ajena de inexistente |

### Dos cosas que importan del cómo

**Sobre el Redis compartido.** Antes de indexar se comprobó que `REDIS_INDEX` resolvía a
`tfc2_catering_rag` y que ese nombre **no** coincidía con los dos índices de otros proyectos que
viven en esa instancia (`t2c2_…_reiki`, `tfc1_…_bodega_politicas`). Importa porque `cargar()` hace
`dropindex(delete_documents=True)` sobre el índice configurado. Después de indexar se verificó que
**los dos ajenos siguen ahí**. La URL se copió por `stdin` del ssh al almacén de config: no se
imprimió, no quedó en el historial ni pasó por el chat.

**Una sospecha que resultó infundada.** La respuesta de alérgenos listaba dos platos chinos con
soya como "sin gluten", lo que parecía contradecir la regla R4 de la PROPUESTA. Se comprobó contra
`src/catalogo/datos.py`: el `Chapsui` usa **tamari** y el `Pollo al wok` lleva **brotes** de soya,
no salsa. Los dos son correctamente sin gluten; el agente respondió bien. Queda anotado porque
descartar una sospecha también es resultado.

### Un hallazgo para mejorar (no bloquea)

**No extrae fechas en lenguaje natural sin año.** "Cotiza … el **12 de diciembre** en Providencia"
→ `pedir_dato: "Para cotizar necesito: la fecha."`; con `2026-12-12` sí la extrae. El
comportamiento es *correcto* —pide el dato en vez de inventarlo— pero en una demo con el docente
lo natural es escribir "el 12 de diciembre". Candidato a mejora en `extraccion.py`.
