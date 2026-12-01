<!--encabezado-grupo-->
> **Archivo:** `evidencias/0012-ingenieria/EVIDENCIAS.md`
> **Objetivo:** Registro 0012 — evidencias de índice, estructura y auditoría.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 2234 · **Última modificación:** 20261128 2234
<!--/encabezado-grupo-->

# Registro 0012 · Evidencias — Índice, estructura y auditoría

## E1 · Archivos producidos / modificados

```
README.md                                   (sección "Documentación — dónde está cada cosa")
docs/historicos/README.md                   (NUEVO · convención de archivo)
docs/manuales/README.md                     (NUEVO · lugar fijo de manuales + mapa)
docs/referencias/auditoria-codigo-muerto.md (NUEVO · reporte del paso 7)
docs/adopcion_ingenieria.md                 (pasos 4~, 5✅, 6~, 7✅)
```

## E2 · Auditoría — evidencia de "muerto" (acoplamiento a podados, sin consumidor)

```
$ grep -rnE "agente_(machinelearning|reiki|bioinformatica|mlbioinformatica|viajes)" tools/
tools/coordinador_web.py:201-205   -> tabla de usuarios con agentes podados
tools/evidencia_robustez.py:70-203 -> A2A_GRAFOS_LOCALES=agente_machinelearning,…; agente_reiki
tools/empaquetar_entrega.py:47     -> 02-ficha-agente_machinelearning.json
(+ monitor_web.py / monitor_puente.py: default a agente_machinelearning → "revisar")

$ grep -nE "scripts|entry|console" pyproject.toml   -> (sin [project.scripts])
# nadie los importa ni los usan los tests  => sin consumidor
```

## E3 · Índice del README presente

```
$ grep -n "Documentación — dónde está cada cosa" README.md
## Documentación — dónde está cada cosa
```

## E4 · Suite (sin cambios de código)

```
uv run pytest -q  ->  191 passed, 10 skipped   (2026-11-28)
```
