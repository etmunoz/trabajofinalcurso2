<!--encabezado-grupo-->
> **Archivo:** `evidencias/0026-encabezados-completar/EVIDENCIAS.md`  
> **Objetivo:** Evidencia del registro 0026 — encabezados §4.1 completos sin reescribir la bitácora.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261201 · **Última modificación:** 20261201
<!--/encabezado-grupo-->

# Evidencias 0026 — Encabezados §4.1

| # | Archivo | Qué prueba |
|---|---|---|
| 01 | [`01-garantia.txt`](01-garantia.txt) | Que el cambio fue **puras inserciones** (0 borradas), que las fechas salieron de **git** y no del reloj, y el caso que cazó la propia garantía |

## Lo medido

```
chequeo §4.1   ->  de 63 archivos pendientes a 0 (OK · 244 archivos)
diff           ->  121 líneas agregadas · 0 borradas · 61 archivos
de las nuevas  ->  121 de 121 son un campo de encabezado (0 tocan contenido)
fechas de hoy  ->  0 líneas nuevas con 20261201 en la bitácora
suite          ->  310 passed, 10 skipped
```

## Qué NO se hizo, y por qué

- **No se reescribió ningún encabezado existente.** El modo por defecto de la herramienta lo haría
  —regenera el `Objetivo:` y pone la fecha de hoy—, y sobre 51 registros de bitácora eso borra
  texto escrito a mano y falsea fechas. Ver §1 del registro.
- **No se tocaron los exentos**: `data/catering/recetas/` (corpus del RAG, se regenera),
  `docs/referencias/` (volcados de la herramienta), `CLAUDE.md`, `docs/PROPUESTA.txt`.
