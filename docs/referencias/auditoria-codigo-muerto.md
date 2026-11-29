<!--encabezado-grupo-->
> **Archivo:** `docs/referencias/auditoria-codigo-muerto.md`
> **Objetivo:** Auditoría ligera (estándar de ingeniería, paso 7): código muerto y referencias cruzadas.
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
<!--/encabezado-grupo-->

# Auditoría ligera — código muerto y referencias cruzadas

**Fecha:** 2026-11-28. **Alcance:** scripts de `tools/` heredados de `tarea_2_curso_2`.
**Regla del estándar:** *auditar no es reparar* — esto es un **reporte**; nada se borra sin tu
confirmación ("sin uso" no es "muerto" hasta verificarlo).

## Método

- Búsqueda de **consumidores**: `import`, `pyproject [project.scripts]`, tests, y menciones en docs.
- Búsqueda de **acoplamiento a agentes podados** (`agente_machinelearning/reiki/bioinformatica/
  mlbioinformatica/viajes`), que ya no existen en este proyecto.

## Hallazgos

### A · Código muerto confirmado (recomendado retirar — requiere tu OK)

Sin consumidor (nadie los importa, no hay `[project.scripts]`, no los usan los tests) **y** acoplados a
agentes podados → si se corrieran, fallarían. Son de la Tarea 2:

| Script | Por qué es muerto |
|---|---|
| `tools/coordinador_web.py` | Consola web multi-agente de T2; su tabla de usuarios referencia `agente_machinelearning`, `agente_reiki`, `agente_bioinformatica`, `agente_mlbioinformatica` (podados). |
| `tools/evidencia_robustez.py` | Script de evidencias de T2; fija `A2A_GRAFOS_LOCALES=agente_machinelearning,…` y consulta `agente_reiki` (podados). |
| `tools/empaquetar_entrega.py` | Empaqueta la entrega de T2; espera `02-ficha-agente_machinelearning.json` (podado). |

**Referencias cruzadas que los mencionan** (actualizar al retirarlos): `PLAN.md` §3 punto 5,
`docs/MEJORAS_FUTURAS.md`, `docs/adopcion_ingenieria.md`.

### B · Revisar (posible obsoleto, no acoplamiento duro)

| Script | Observación |
|---|---|
| `tools/monitor_web.py` | Título por defecto `agente_machinelearning`; es un visor "puente" de T2. ¿Se usa en este proyecto o lo cubre `src/canales/monitor.py`? |
| `tools/monitor_puente.py` | Igual que el anterior (puente de monitor de T2). |

### C · Nit cosmético

- `tools/configurar_fichas.py`: el ejemplo del docstring menciona `agente_reiki`. El script sirve
  (configura fichas), solo el ejemplo quedó viejo.

### D · Tools que SÍ se usan en este proyecto (no tocar)

`cargar_catalogo_pg.py` (siembra el catálogo en PostgreSQL · Hito 2), `generar_docs_rag.py` (corpus RAG),
`aplicar_encabezados.py`, `configurar_fichas.py`, `exportar_pdf.py`, `txt_a_png.py`,
`guardar_evidencias.py`, `reset_evaluador.py`, `probar_gemini.py`, `prueba_voz_correo.py`,
`qa_entrega.py`.

## Recomendación

Retirar **A** (3 scripts) y actualizar sus menciones; **decidir B** (monitor_web / monitor_puente) según
si los usan; corregir **C** cuando se toque el archivo. Es **limpieza, no urgencia**: no bloquea la
construcción del `agente_catering`. La eliminación se hace en un PR aparte, con tu confirmación.
