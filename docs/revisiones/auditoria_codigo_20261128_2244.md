<!--encabezado-grupo-->
> **Archivo:** `docs/revisiones/auditoria_codigo_20261128_2244.md`
> **Objetivo:** Auditoría de código consolidada (paso 7): referencias cruzadas calibradas + lectura.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 2245 · **Última modificación:** 20261128 2245
<!--/encabezado-grupo-->

# Auditoría de código — 2026-11-28 22:44

**Herramienta:** `ingenieria referencias_cruzadas` (plugin `etmunoz/ingenieria` 2.16.0), config calibrada
a este repo en [`referencias_cruzadas.toml`](../../referencias_cruzadas.toml). Reporte crudo generado en
[`docs/referencias/`](../referencias/). **Regla:** auditar es reportar — **no se borró nada**.

## Calibración (para que el número signifique algo)

- Inventario: **1050 objetos** (94 módulos · 681 funciones · 179 constantes · 96 documentos), **5507
  aristas**. Conteo **plausible** para el tamaño del repo (95 `.py`, 97 `.md`) → la herramienta sí miró.
- **Falsos positivos silenciados: 16** (declarados con motivo en el `.toml`): métodos `do_GET/do_POST/
  log_message` de `http.server` (invocados por el framework) en `web/monitor/admin` y en los tools, y
  overrides de urllib. Los 4 grafos A2A y los tools manuales se declararon como **entrypoints** (los carga
  `langgraph.json` por nombre, o los corre una persona).
- **Enlaces rotos entre documentos (`ref_rota`): 0.**

## Hallazgos reales (5) — ordenados por severidad · confianza

Ninguno **rompe algo si se toca** (no hay handlers ni registros dinámicos entre ellos). Todos son
**código sin uso**; confianza **media** (verificado buscando el símbolo en TODO el repo: sin llamadas).

| # | Objeto | Tipo | Confianza | Lectura |
|---|---|---|---|---|
| 1 | `src/integraciones/ejemplo_mcp_langgraph.py` (módulo) | huérfano | media | Archivo **de ejemplo** (el nombre lo dice); nadie lo importa. Decidir: conservar como muestra documentada o retirar. |
| 2 | `src/integraciones/ejemplo_mcp_langgraph.py::consultar_meteosource` | sin uso | media | Función dentro de ese ejemplo. Sigue a (1). |
| 3 | `src/coordinador/auth.py::modo_demo` | sin uso | media | Sin llamadas. Confirmar si el login la necesitará; si no, retirar. |
| 4 | `src/memoria/bd.py::guardar_nombre` | sin uso | media | API del store ("recordar el nombre del usuario") **sin cablear** todavía. Probable uso por el canal web / `agente_catering`. No retirar sin confirmar. |
| 5 | `src/memoria/bd.py::obtener_nombre` | sin uso | media | Igual que (4): su par de lectura. |

## Hallazgos por lectura (complemento, no los da la herramienta)

De la auditoría manual previa ([`docs/referencias/auditoria-codigo-muerto.md`](../referencias/auditoria-codigo-muerto.md)),
por **acoplamiento a agentes podados** (señal más fuerte que el grafo de imports):

| Objeto | Tipo | Confianza | Lectura |
|---|---|---|---|
| `tools/coordinador_web.py` | código muerto | alta | Consola multi-agente de T2; tabla de usuarios con `agente_machinelearning/reiki/bioinformatica` (podados). |
| `tools/evidencia_robustez.py` | código muerto | alta | Script de evidencias de T2; fija `agente_machinelearning`/consulta `agente_reiki`. |
| `tools/empaquetar_entrega.py` | código muerto | alta | Empaqueta la entrega de T2; espera `ficha-agente_machinelearning.json`. |
| `tools/monitor_web.py`, `tools/monitor_puente.py` | a revisar | media | Visores "puente" de T2 (huérfanos); ¿los cubre `src/canales/monitor.py`? |

## Recomendación

- **Alta:** retirar los 3 scripts de T2 (`coordinador_web`, `evidencia_robustez`, `empaquetar_entrega`) +
  decidir `monitor_web`/`monitor_puente` → **un PR de limpieza aparte, con tu OK**, actualizando sus
  menciones en `PLAN.md`/`MEJORAS_FUTURAS.md`/`adopcion_ingenieria.md`.
- **Media:** decidir `ejemplo_mcp_langgraph.py` (muestra vs retiro) y `auth.py::modo_demo`.
- **No tocar sin confirmar:** `bd.guardar_nombre/obtener_nombre` — probable API para el `agente_catering`.

**Nada bloquea** la construcción del `agente_catering`. La limpieza es higiene, no urgencia.
