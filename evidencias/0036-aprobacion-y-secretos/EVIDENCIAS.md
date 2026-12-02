<!--encabezado-grupo-->
> **Archivo:** `evidencias/0036-aprobacion-y-secretos/EVIDENCIAS.md`  
> **Objetivo:** Evidencia del registro 0036 — separación observar/accionar y enmascarado de credenciales.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Evidencias 0036 — Observar vs. accionar

| # | Archivo | Qué prueba |
|---|---|---|
| 01 | [`01-separacion.txt`](01-separacion.txt) | La fuga de `REDIS_URL` y su arreglo, que el monitor quedó sin ninguna acción, la matriz de quién aprueba, los cuatro secretos rotables y el error de orden que cazó una prueba |

## Lo medido

```
enmascarado      ->  3 URL con credencial ocultas · 2 valores normales legibles
monitor          ->  /aprobar y /config responden 410 y no ejecutan nada
aprobar          ->  supervisor sí, y NO le abre el resto de la administración
secretos         ->  4 rotables, 0 campos en texto plano, 0 formularios para un lector
suite            ->  444 passed, 10 skipped  (venía de 435)
```

## Qué NO se probó, y por qué

- **No está desplegado.** Nivel de estado **0/3 en servicio**.
- **No se probó una rotación real de secreto**: escribir `GOOGLE_API_KEY` en el almacén de
  producción cambiaría la clave que usa el sistema. Se prueba que el formulario no filtra el valor
  y que el permiso lo frena; lo que hace `ajustes.set()` ya estaba cubierto.
- **No se rotó la clave del Redis**, aunque estuvo expuesta: es decisión del PM y ahora tiene la
  pantalla para hacerlo.
