<!--encabezado-grupo-->
> **Archivo:** `evidencias/0032-traza-por-paso/EVIDENCIAS.md`  
> **Objetivo:** Evidencia del registro 0032 — traza por paso y rastro de lo que no termina.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Evidencias 0032 — Traza por paso

| # | Archivo | Qué prueba |
|---|---|---|
| 01 | [`01-traza.txt`](01-traza.txt) | Una ejecución real paso a paso (con la herramienta cronometrada aparte), una que **se cae en medio** y queda marcada con su último paso, y el bug que cazó la prueba de integración |

## Lo medido

```
ejecución normal   ->  9 pasos con sus ms; listar_platos 200 ms de los 238 de su nodo
ejecución caída    ->  estado=error, desenlace="error en clasificar", 2 pasos
suite              ->  394 passed, 10 skipped  (venía de 368)
pruebas nuevas     ->  26
```

## Qué NO se probó, y por qué

- **No está desplegado.** Nivel de estado **0/3 en servicio**.
- **No se probó contra PostgreSQL real**, ni la migración `ALTER TABLE` aplicándose de verdad: el
  almacén de pruebas es InMem y la tabla se crea de cero con el esquema nuevo. La migración se
  verifica en lo que importa —**que no pueda tumbar el almacén**— y eso sí tiene prueba.
- **La poda no se ejercita con datos viejos**: habría que fabricar filas con `ts` antiguo, y el
  valor de la prueba sería bajo frente a lo que fija (que no lanza y devuelve un número).
