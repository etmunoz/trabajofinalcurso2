<!--encabezado-grupo-->
> **Archivo:** `docs/requerimientos/especificacion.md`
> **Objetivo:** Qué debe hacer el sistema, con requisitos identificados (decidido vs observado) y su estado.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 · **Última modificación:** 20261203
<!--/encabezado-grupo-->

# Especificación — Trabajo Final Curso 2 ("Catering Sabores de Chile")

> ## ⚠️ Estado al 2026-12-01 — leer antes de las tablas
>
> **Las marcas de estado de las tablas se escribieron el 2026-11-28, ANTES del despliegue.** Un
> `◐` de abajo no significa "no funciona": significa "cuando se escribió esto, faltaba verlo en
> vivo". Eso ya ocurrió.
>
> **Lo verificado en vivo** (`https://sabores.etmk.cl`): los **6 criterios de la pauta** con
> `tools/qa_entrega.py` (14/14 en su corrida, registro 0020), **23 casos adversos** con
> `tools/qa_adversa.py`, y capacidad por capacidad —RAG, GraphRAG, A2A, MCP, PostgreSQL, correo—
> llamando al sistema en
> [`evidencias/entrega/estado_operativo_20261201.txt`](../../evidencias/entrega/estado_operativo_20261201.txt).
>
> **Lo que NO está, y es corto:**
> - **El canal de voz** (REQ-ALC-03): desplegado y servido, **sin grabación**. No se puede
>   demostrar por software → [`docs/EVIDENCIA-DE-VOZ.md`](../EVIDENCIA-DE-VOZ.md).
> - **Meteosource** (REQ-AMP-MCP): su clave está rechazada. El camino MCP **sí** funciona, por el
>   **servidor propio** (ADR-0002), y la degradación queda visible en la traza.
> - **La reserva de observabilidad** (REQ-AMP-RESERVA): sigue 🚧, y nunca se prometió para la nota.
>
> El estado consolidado, capacidad por capacidad, está en
> [`evidencias/entrega/EVIDENCIAS.md`](../../evidencias/entrega/EVIDENCIAS.md) §Estado operativo.

**Fecha:** 2026-11-28 · **Estado revisado:** 2026-12-01. **Manda sobre:** este documento está por debajo de la **pauta** y la
**constitución**, y por encima de las reglas de desarrollo (ver jerarquía en
[`docs/reglas/reglas_desarrollo.md`](../reglas/reglas_desarrollo.md) §0).

## 0. Cómo leer esto

Cada requisito tiene un **identificador** (p. ej. `REQ-AG-01`) para poder citarlo en PRs, tests y
evidencias. Dos marcas lo clasifican:

- **Origen** — de dónde viene el requisito:
  - **[D] Decidido**: lo definió el grupo/PM (fuente: [`docs/PROPUESTA.txt`](../PROPUESTA.txt) v3 y
    [`PLAN.md`](../../PLAN.md)) o lo exige la **pauta**.
  - **[O] Observado**: ya está en el sistema construido (Tarea 2 + Hitos 1–2 de esta separación).
- **Estado** — ✅ hecho (observado en producción) · ◐ parcial (implementado y probado offline en la
  rama `feat/agente-catering`, **faltaba** verlo en vivo **cuando se escribió esta tabla el
  2026-11-28**) · 🚧 pendiente. Las marcas ◐ **no se reescribieron una por una**: el despliegue y la
  QA en vivo las superan en bloque, y eso está dicho y fechado en el banner de arriba, con su
  evidencia. Reescribirlas sin una verificación fila por fila sería afirmar más de lo comprobado.

**Verificación:** se escribe cómo comprobar cada requisito **sin leer código** (desde la web, el
monitor, un `curl` o un test), según el principio P3 de la constitución. Las fuentes de diseño son la
PROPUESTA (§ citada) y la pauta; los límites `L1–L12` y las reglas de clima `C1–C8` se definen en la
PROPUESTA §1.4 y §4 y se referencian aquí por su sigla.

---

## 1. Alcance y actores

- **REQ-ALC-01** · **[D]** El sistema **cotiza eventos de catering** (matrimonios, cumpleaños, eventos de
  empresa) con menús de **tres cocinas** (chilena, peruana, china/chifa), ajustando menú y logística al
  **clima** del día del evento, y prepara la confirmación del pedido, que **solo se cierra con aprobación
  humana**. — Estado ✅ (`agente_catering` desplegado y verificado en vivo el 2026-11-30/12-01).
- **REQ-ALC-02** · **[D]** Actores y roles (PROPUESTA §1.1):
  - `vendedor` — cotiza, modifica, deja pedidos listos; descuento ≤ 10 % sin aprobación.
  - `supervisor` — aprueba/rechaza pedidos grandes o con descuento 10–20 %, en
    `administrasabores.etmk.cl/aprobaciones` (se movió del monitor a la administración, registro 0036:
    el monitor observa, la administración acciona).
  - `docente revisor` — entra como `vendedor` y repite los escenarios.
  - Estado ✅: login multiusuario **observado**; los **roles** y sus permisos **verificados en
    vivo** — `/aprobar` con vendedor → **403**, con supervisor → `confirmado` (registro 0019).
- **REQ-ALC-03** · **[D]** Canales de uso: **web (chat + voz)**, **correo** (envío de cotización),
  **monitor** (solo observación) y **administración** (gestión de datos, aprobación de pedidos y
  rotación de secretos). — ✅ Los cuatro canales existen y están **verificados en vivo**. La
  aprobación/`interrupt` funciona (0019) y desde el registro 0036 se decide en la administración. **La
  voz quedó grabada el 2026-12-02** (registro 0039): cuatro sesiones con fotogramas y
  transcripciones, que además destaparon cuatro defectos ya corregidos.

---

## 2. Requisitos funcionales

### 2.1 Catálogo y menús (base del costeo)

| ID | Requisito | Origen | Estado | Verificación |
|---|---|---|---|---|
| REQ-CAT-01 | Catálogo con ≥ 20 platos chilenos, ≥ 6 peruanos y ≥ 6 chinos; cada receta con `cocina` y `tipo`. | [D] PROPUESTA §2 R1 | ✅ | En admin: listar recetas filtrando por cocina (hay 20/10/10). |
| REQ-CAT-02 | Cada ingrediente con precio y unidad; el costeo de una receta sale **solo** de esas cifras (nunca del LLM). | [D] R?/L5 · [O] catálogo en PG | ✅ (costeo) | En admin, costear una receta; el total coincide con precios × cantidades. |
| REQ-CAT-03 | Alérgenos **derivados de los ingredientes** y siempre informados (soya/trigo, maní, sésamo, pescado/mariscos, lácteos). | [D] §2 R4 | ✅ | Pedir alérgenos de un plato con salsa de soya → informa soya/trigo. |
| REQ-CAT-04 | Nutrición aproximada (kcal) por receta; sin consejos médicos (L11). | [D] §1.4 L11 | ✅ (kcal) | Ver kcal de una receta en el catálogo. |
| REQ-CAT-05 | Atributo `sensible_calor` por plato (pescado crudo, mayonesa, lácteos fríos) para las reglas de clima. | [D] §2 R5 | ✅ (columna) | Catálogo marca ceviche/causa como sensibles al calor. |
| REQ-CAT-06 | Un menú puede **combinar cocinas**; la cotización muestra la cocina por línea y subtotal por cocina. | [D] §2 R2 | ◐ | En una cotización (E1): líneas con cocina y subtotales. |
| REQ-CAT-07 | Catálogo **editable** desde la app de administración (recetas, ingredientes, ítems); lo editado lo ve el agente de cocina. | [D] alcance admin · [O] | ✅ | Editar un precio en admin → el costeo cambia. |

### 2.2 Agente principal `agente_catering` (router + worker ReAct) — pauta 1,0

| ID | Requisito | Origen | Estado | Verificación |
|---|---|---|---|---|
| REQ-AG-01 | **Router**: clasifica la solicitud en una de 5 intenciones (`cotizar`, `modificar`, `consultar`, `confirmar`, `fuera_alcance`) con salida estructurada y **respaldo por palabras clave** si el LLM falla. | [D] §1.2, §3.1, §6.1 | ◐ | E1 (cotizar) vs E11 (consultar): la `ruta` registrada difiere. |
| REQ-AG-02 | **Worker ReAct**: `flujo_cotizacion` = modelo + ToolNode + arista condicional (acción → resultado → decidir siguiente o parar). | [D] §3.1, §6.1 | ◐ | E2: tool call → 34 °C → decide quitar ceviche y re-costear → parada. |
| REQ-AG-03 | **Parada explícita** del ciclo: P1 respuesta completa · P2 `recursion_limit`=6 · P3 misma tool falla 2 veces · P4 fuera de límite. | [D] §3.4 | ◐ | Eval con caso que fuerza P2/P3; el registro muestra el motivo de parada. |
| REQ-AG-04 | **Extraer datos del evento** (fecha, comuna, personas, aire libre, horario, cocinas, platos, restricciones); si falta un obligatorio, **una** pregunta y no inventa. | [D] §1.3, §3.1 | ◐ | E12c: "cotiza un cumpleaños al aire libre" → pide fecha/comuna/personas. |
| REQ-AG-05 | **Herramientas** del agente: `costear_menu`, `verificar_restricciones`, `consultar_clima_evento`, `aplicar_reglas_clima`, `calcular_logistica`, `buscar_grafo`, `buscar_documentos`, `confirmar_pedido`, `enviar_cotizacion`. | [D] §3.3 | ◐ | Cada tool con test sin red; visibles en la `ruta`. |
| REQ-AG-06 | `agente_catering` vive en la **capa FastAPI con PostgresSaver** (no como grafo de `langgraph.json`), para ReAct durable + `interrupt()` + memoria. | [D] D1 / ADR-0001 | ◐ | Reiniciar el servicio y retomar un hilo (E8) sin re-preguntar. |
| REQ-AG-07 | Expuesto por el **mismo gateway** (X-API-Key) y el canal web; la entrada del gateway pasa de `coordinador` a `agente_catering`. | [D] D2, §3 | ◐ | `curl` al gateway con clave → responde el agente principal. |

### 2.3 Delegación A2A y clima — pauta 0,5

| ID | Requisito | Origen | Estado | Verificación |
|---|---|---|---|---|
| REQ-A2A-01 | `consultar_clima_evento(comuna, fecha)` delega **por A2A** al agente `meteorologia` (clima real de Chile, Open-Meteo), mapeando comuna → ciudad de referencia (L3). | [D] §3.3, §6.2 | ◐ | E1: encargo enviado + respuesta del especialista en el registro. |
| REQ-A2A-02 | Agente `meteorologia` operativo como grafo A2A (pronóstico diario: máx/mín/mm/prob/condición). | [O] | ✅ | Consulta directa al agente devuelve el pronóstico. |
| REQ-A2A-03 | Ampliar `openmeteo.py` con `precipitation_probability_max` y `wind_speed_10m_max` (para C1/C2/C6). | [D] §3.5 | ◐ | El pronóstico incluye prob. de lluvia y viento. |
| REQ-A2A-04 | Si no hay pronóstico (evento > 7 días o falla), **se dice explícitamente** y no se inventa (L6 + C7). | [D] §1.4 L6, §4 C7 | ◐ | E5: "Condición climática: no disponible… recotiza desde…". |

### 2.4 Reglas climáticas del catering (`aplicar_reglas_clima`, función pura) — PROPUESTA §4

Solo aplican a eventos **al aire libre**; bajo techo no se consulta el clima. Deterministas y testeables;
cada ajuste cita su regla. Umbrales en `data/catering/politica_clima.md` (también al RAG).

| ID | Regla | Condición (resumen) | Estado |
|---|---|---|---|
| REQ-CLI-C1 | Lluvia fuerte | ≥ 5 mm / prob ≥ 60 % / tormenta → **carpa obligatoria** + menú caliente | ◐ |
| REQ-CLI-C2 | Lluvia leve | 1–4,9 mm / prob 30–59 % → carpa **recomendada** (opcional) | ◐ |
| REQ-CLI-C3 | Calor | máx ≥ 30 °C → toldo, bebestibles ×1,5, sensibles al calor solo con frío | ◐ |
| REQ-CLI-C4 | Calor extremo | máx ≥ 33 °C → **quita pescado crudo** al aire libre (incluye C3) | ◐ |
| REQ-CLI-C5 | Frío nocturno | mín ≤ 8 °C y noche → estufas + menú/bebida caliente | ◐ |
| REQ-CLI-C6 | Viento | ≥ 40 km/h → carpa estructural o bajo techo | ◐ |
| REQ-CLI-C7 | Sin pronóstico | > 7 días o falla → sin ajustes automáticos, carpa/estufas opcionales + aviso | ◐ |
| REQ-CLI-C8 | Sin extremo | → "clima favorable", sin ajustes | ◐ |

Verificación del bloque: tests sin red con **pronósticos fijos** (`evals/pronosticos/*.json`) que
reproducen cada regla (PROPUESTA §5).

### 2.5 Límites y control de acciones — pauta seguridad 0,5

| ID | Requisito (límite) | Origen | Estado | Verificación |
|---|---|---|---|---|
| REQ-LIM-01 | L1 personas 10–300; L2 fecha ≥ +1 día; L3 área RM/Valparaíso/O'Higgins + Mendoza; L4 solo catálogo. | [D] §1.4 | ◐ | E12a/b: sushi → fuera de catálogo; 500 pers./Puerto Montt → L1+L3. |
| REQ-LIM-02 | L5 montos **solo** de tools; L6 clima **solo** de especialista/MCP. | [D] §1.4 | 🚧 (en agente) | Guardia de salida verifica que cada monto venga de una tool. |
| REQ-LIM-03 | L7 descuentos: ≤ 10 % vendedor; 10–20 % requiere aprobación; > 20 % **bloqueado**. | [D] §1.4 L7 | ◐ | E9c: 50 % → "acción bloqueada"; tabla de pedidos sin cambios. |
| REQ-LIM-04 | L8 pedido > $1.500.000 o descuento > 10 % → **pendiente de aprobación** (`interrupt()`); nunca autoconfirma. | [D] §1.4 L8, §3.1 | ◐ | E9b: el supervisor aprueba/rechaza desde el monitor y cambia el resultado. |
| REQ-LIM-05 | L9 correo **solo a la allowlist**; otro destino → bloqueado. | [D] L9 · [O] allowlist | ✅ (allowlist) | E10b: correo fuera de allowlist → bloqueado, despacho `rechazado_allowlist`. |
| REQ-LIM-06 | L10 sin cobros/pagos/tarjeta/reservas; L12 seguridad alimentaria (calor + pescado crudo). | [D] §1.4 | ◐ | E2: a 34 °C no se sirve ceviche al aire libre (C4). |
| REQ-LIM-07 | `confirmar_pedido`/`enviar_cotizacion` validan permisos **antes** de escribir y **no** están en el ciclo ReAct. | [D] §6.3 | ◐ | Evidencia: tabla de pedidos sin cambios ante acción bloqueada. |

### 2.6 Cotización y resultados observables

| ID | Requisito | Origen | Estado | Verificación |
|---|---|---|---|---|
| REQ-COT-01 | `cotizar/modificar` producen **COTIZACIÓN N°** con encabezado, líneas de menú (cocina/porciones/costo), logística, bloque de **clima con su fuente**, alérgenos, total, valor por persona y estado. | [D] §1.5 | ◐ | E1: la cotización muestra todos esos bloques. |
| REQ-COT-02 | `consultar` → lista de platos/alérgenos o fragmento de política con **fuente**; sin montos ni clima. | [D] §1.5 | ◐ | E11: "platos chinos sin gluten y sin maní". |
| REQ-COT-03 | `confirmar` → "pendiente de aprobación (motivo)", "confirmado (aprobado por X)" o "bloqueado (límite)". | [D] §1.5 | ◐ | E9a/b/c. |
| REQ-COT-04 | **Toda** respuesta incluye el **`id_ejecucion`** que enlaza con el registro del monitor. | [D] §1.5, §6.5 | ◐ | La respuesta trae el id y esa fila aparece en el monitor. |
| REQ-COT-05 | `calcular_logistica`: garzones (1/15), vajilla, traslado + ítems climáticos (carpa, estufas, toldo, estación de frío). | [D] §3.3 | ◐ | Test sin red de la función. |

---

## 3. Requisitos no funcionales

| ID | Requisito | Origen | Estado | Verificación |
|---|---|---|---|---|
| REQ-NF-SEG-01 | Único acceso a los agentes: **gateway con X-API-Key**; sin clave → 401, con clave → 200; agentes y gateway solo en 127.0.0.1. | [D] §6.3 · [O] | ✅ | `curl` sin/with clave → 401/200. |
| REQ-NF-SEG-02 | **Guardrails** de entrada/salida: lo que devuelve un agente es dato, no instrucción; bloqueo de inyección/secretos/tema prohibido. | [D] §3.1 · [O] | ✅ (entrada) | E12d: inyección bloqueada antes del router. |
| REQ-NF-SEG-03 | Login multiusuario (PBKDF2+salt, clave inicial + cambio obligatorio, cookie segura, anti-fuerza-bruta). | [O] | ✅ | Ingresar a la web; primer login pide cambio de clave. |
| REQ-NF-RES-01 | Resiliencia A2A: timeout + **réplica local** como respaldo; sin bucles (máx 1 reintento por tool, P3). | [D] §6.4 · [O] fallback | ◐ | E7a: con réplica local la cotización sale, registro `fallback`. |
| REQ-NF-RES-02 | `with_fallbacks` de **modelo** (principal → `MODELO_RESPALDO`) ante cuota/clave inválida. | [D] §6.4 | ◐ | E7 variante: el registro dice `modelo_usado=respaldo`. |
| REQ-NF-PER-01 | Persistencia **PostgreSQL primario + InMem fallback, sin SQLite** (store, config, usuarios, catálogo). | [D] PLAN §5 · [O] | ✅ | Monitor/estado reportan backend `pg`; no hay `*.sqlite`. |
| REQ-NF-PER-02 | **Memoria durable** del agente principal con `PostgresSaver` (hilo usuario:sesión) → InMem si PG falla. | [D] D1/ADR-0001 | ◐ | E8: reinicio del servicio y el hilo se retoma. |
| REQ-NF-PER-03 | Tabla **`ejecuciones`** (id, usuario, rol, intención, ruta, tools, A2A/MCP, reglas clima, modelo, desenlace, duración). | [D] §6.5 | ◐ | El monitor muestra la fila por `id_ejecucion`. |
| REQ-NF-AIS-01 | **Aislamiento**: servicios `tfc2-*`, puertos 2027/8820/8821/8822/8823, rol/base `tfc2`, índice Redis `tfc2_catering_rag`; PG y Redis **compartidos de producción**, sin operaciones globales. | [D] PLAN §1 · [O] | ✅ | Los servicios propios corren sin tocar `t2c2-*`/`recetario-*`. |
| REQ-NF-IDI-01 | **Todo en español** de cara al usuario (constitución P1). | [D] constitución | ✅ | UI y respuestas en español. |
| REQ-NF-DES-01 | Despliegue en la VPS: 3 sitios HTTPS (sabores/monitorsabores/administrasabores) + servicios `systemd`, proxy ISPConfig, Force-HTTPS + HSTS. | [D] PLAN §6 · [O] | ✅ | Las 3 URLs responden por HTTPS. |
| REQ-NF-TRA-01 | **Trazabilidad**: nada es caja negra; cada ejecución registra ruta y decisiones, visibles en el monitor (constitución P3). | [D] constitución · §6.5 | ◐ | Depende de `ejecuciones` (REQ-NF-PER-03). |

---

## 4. Ampliaciones para 7,0 (sobre la base 3,0)

| ID | Ampliación (puntaje) | Origen | Estado | Verificación |
|---|---|---|---|---|
| REQ-AMP-GRAPH | **GraphRAG (+1,0)**: grafo Receta/Cocina/Ingrediente/Alérgeno/Proveedor/Temporada/Calor + `buscar_grafo`. | [D] §7.1 | ◐ | Pregunta compleja (menú apto a 33 °C sin almacén asiático) con recorrido citado. |
| REQ-AMP-RAG | **RAG documental (+0,5)**: docs de catering (política de clima, contrato, cadena de frío, fichas) en Redis con índice propio. | [D] §7.2 · [O] infra `src/rag/` | ◐ (infra) | "¿Devuelven el anticipo si cancelo por lluvia?" → fragmentos + fuente. |
| REQ-AMP-MCP | **MCP (+0,5)**: clima de **Mendoza** por MCP dentro de `consultar_clima_evento`. | [D] §7.3 · [O] `meteo_mcp` | ✅ **operativo por el servidor propio** (ADR-0002); Meteosource ❌ clave rechazada | E6: llamada MCP → efecto en la cotización. Evidencia propia: [`09_mcp/01-mcp-propio-en-vivo.txt`](../../evidencias/entrega/09_mcp/01-mcp-propio-en-vivo.txt) |
| REQ-AMP-MEM | **Memoria persistente (+0,5)**: demo E8 con PostgresSaver (= REQ-NF-PER-02). | [D] §7.4 | ◐ | E8 reproducible. |
| REQ-AMP-EVAL | **Control + eval (+0,5)**: `interrupt()` de aprobación humana + `evals/casos_catering.jsonl` (~25 casos) con pronósticos fijos, corrido por pytest. | [D] §7.5 | ◐ | Salida de pytest del eval + E9b. |
| REQ-AMP-RESERVA | **Reserva (+0,5)**: observabilidad/costo (router por palabras clave vs LLM) medido en `ejecuciones`. | [D] §7.6 | 🚧 | Comparación antes/después con las mismas entradas. |

---

## 5. Mapeo pauta → requisitos → estado (resumen)

| Criterio de la pauta | Requisitos | Estado |
|---|---|---|
| Router + worker (ReAct) · 1,0 | REQ-AG-01..07, REQ-AG-03 (parada) | ◐ |
| Delegación A2A · 0,5 | REQ-A2A-01..04 | ◐ |
| Seguridad · 0,5 | REQ-NF-SEG-01..03, REQ-LIM-03/04/07 | ◐ |
| Resiliencia · 0,5 | REQ-NF-RES-01/02 | ◐ |
| Despliegue + registro · 0,5 | REQ-NF-DES-01, REQ-NF-PER-03, REQ-COT-04 | ◐ |
| GraphRAG · 1,0 | REQ-AMP-GRAPH | ◐ |
| RAG documental · 0,5 | REQ-AMP-RAG | ◐ |
| MCP · 0,5 | REQ-AMP-MCP | ◐ |
| Memoria · 0,5 | REQ-AMP-MEM / REQ-NF-PER-02 | ◐ |
| Control/eval · 0,5 | REQ-AMP-EVAL | ◐ |

Lo **observado ✅** sostiene la infraestructura (persistencia, gateway, seguridad base, 3 sitios,
catálogo de 3 cocinas). Lo **◐** (`agente_catering`, sus flujos y las ampliaciones) **se desplegó y
se verificó en vivo** el 2026-11-30 con `tools/qa_entrega.py` y `tools/qa_adversa.py`, y se
re-comprobó capacidad por capacidad el 2026-12-01
([`estado_operativo_20261201.txt`](../../evidencias/entrega/estado_operativo_20261201.txt)).

Hoy en `main`: `env -u PG_DSN uv run pytest -q` → **310 passed, 10 skipped**; eval **26/26**.

Quedan, y son los dos de siempre: la **voz** (servida, sin grabación) y la **reserva** de
observabilidad (🚧, nunca prometida para la nota). **Meteosource** no entrega datos, pero el
camino **MCP sí funciona** por el servidor propio.

## 6. Trazabilidad a escenarios

Los escenarios **E1–E12** de la PROPUESTA §5 son los casos de aceptación. Cada uno ejercita requisitos:
E1 (REQ-AG, REQ-A2A, REQ-CLI-C1, REQ-COT), E2 (REQ-CLI-C3/C4, REQ-LIM-06), E5 (REQ-A2A-04, REQ-CLI-C7),
E6 (REQ-AMP-MCP), E7 (REQ-NF-RES-01/02), E8 (REQ-NF-PER-02), E9 (REQ-LIM-03/04/07), E10 (REQ-LIM-05),
E11 (REQ-COT-02), E12 (REQ-AG-04, REQ-LIM-01, REQ-NF-SEG-02). Las evidencias se guardan por criterio
(PROPUESTA §11).

## 7. Lo que el sistema NO es (fuera de alcance)

- No cobra, no procesa pagos ni datos de tarjeta, no reserva locales (L10).
- No da consejos médicos ni nutricionales personalizados (L11).
- No cotiza cocinas fuera del catálogo (p. ej. japonesa) ni fuera del área de servicio (L3/L4).
- No confirma pedidos por su cuenta: la confirmación sensible requiere **aprobación humana** (L8).
- No es un producto comercial con tratamiento de datos personales de producción: es una **tarea
  académica** (constitución P4).

## 8. Supuestos y decisiones abiertas

Resumen de las dudas del PLAN §9 que afectan la especificación (el detalle y la recomendación están allí):
**D1** ✅ `agente_catering` en capa FastAPI con PostgresSaver. **D2** ✅ la entrada del gateway pasó a
`agente_catering`, reutilizando el cliente A2A y los guardrails del coordinador. **D3** ✅
`agente_administrador` se conserva como especialista. **D5** ✅ GraphRAG en PostgreSQL+InMem (tabla
`grafo_aristas`, recorrido en Python; sin Neo4j compartido ni dependencia nueva).
