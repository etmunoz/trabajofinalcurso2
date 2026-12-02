<!--encabezado-grupo-->
> **Archivo:** `evidencias/0029-clave-inicial/EVIDENCIAS.md`  
> **Objetivo:** Evidencia del registro 0029 — la clave inicial ya no abre el monitor ni la administración.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Evidencias 0029 — La clave inicial no abre el monitor ni la administración

| # | Archivo | Qué prueba |
|---|---|---|
| 01 | [`01-hueco.txt`](01-hueco.txt) | Cómo apareció (leyendo la tabla, no por una prueba), el alcance **medido** en producción, la ventana de exposición y las cuatro pruebas que lo fijan |

## Lo medido

```
cuentas expuestas   ->  1 (ezequiel: admin + clave inicial compartida)
cuentas con clave inicial pero rol 'user'  ->  4 (el rol ya las rechazaba)
suite               ->  346 passed, 10 skipped (venía de 342)
pruebas nuevas      ->  4
```

## Qué NO se probó, y por qué

- **No está desplegado.** Nivel de estado **0/3 en servicio**. Lo que cierra el caso mientras tanto
  es que la cuenta expuesta estrene su clave en el chat, que no necesita despliegue.
- **No se tocó ninguna clave.** El arreglo cierra una puerta; no resetea cuentas. Resetearle la
  clave a alguien es decisión del PM, y ahora se hace desde el módulo de usuarios.
