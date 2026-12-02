<!--encabezado-grupo-->
> **Archivo:** `evidencias/0035-d8-y-backlog/EVIDENCIAS.md`  
> **Objetivo:** Evidencia del registro 0035 — D8 y la escritura en la base de otro proyecto.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Evidencias 0035 — D8 y la base ajena

| # | Archivo | Qué prueba |
|---|---|---|
| 01 | [`01-contaminacion.txt`](01-contaminacion.txt) | Cómo se descubrió, **qué filas son mías y cuáles no** (medido por fecha), cómo quedó el `.env` con los secretos intactos, y por qué estuvo abierta cinco días |

## Lo medido

```
backend antes   ->  pg, base t2c2 (la de tarea_2_curso_2)
filas mías      ->  364 en 4 tablas de ESTE proyecto, todas del 2026-12-02
datos ajenos    ->  0 pisados (accesos/conversaciones/despachos son del 2026-11-28)
backend después ->  mem, DSN al rol y base tfc2
secretos        ->  los 5 presentes e intactos
```

## Qué NO se hizo, y por qué

- **No se limpió la base `t2c2`.** Borrar en la base de otro proyecto es lo que el Anexo D manda
  preguntar antes. La sentencia propuesta está en el registro §5, sin ejecutar.
- **No se revisaron `recetas`/`ingredientes`/`receta_items`** de esa base: no tienen columna `ts`,
  así que no se puede saber por fecha si son de `tarea_2` o de este proyecto. Solo el PM puede
  decidirlo, y se dice en vez de adivinar.
- **No se creó la base local `tfc2`.** Sin ella el almacén cae a InMem, que es el fallback por
  diseño; crear una base es una acción sobre el PostgreSQL del Mac y la decide el PM.
