<!--encabezado-grupo-->
> **Archivo:** `evidencias/0031-rol-lector/EVIDENCIAS.md`  
> **Objetivo:** Evidencia del registro 0031 — el rol de revisión: ver sin accionar.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Evidencias 0031 — Ver sin accionar

| # | Archivo | Qué prueba |
|---|---|---|
| 01 | [`01-ver-sin-accionar.txt`](01-ver-sin-accionar.txt) | La matriz de permisos con sus dos columnas por sitio, que la interfaz no ofrece lo que va a rechazar, y que un POST armado a mano **con token válido** tampoco cambia nada |

## Lo medido

```
vista de usuarios en modo lectura  ->  0 formularios POST
POST con csrf válido como lector   ->  403 en las 8 rutas de acción, tabla intacta
suite                              ->  365 passed, 10 skipped  (venía de 350)
```

## Qué NO se probó, y por qué

- **No está desplegado.** Nivel de estado **0/3 en servicio**.
- **No se probó contra la tabla real.** Dobles en memoria, a propósito: la tabla de producción
  tiene cuentas de personas y las reglas §6 prohíben que una prueba escriba sobre datos reales.
- **No se cambió ninguna clave.** `cristobal` y `jose` siguen con la clave inicial compartida; eso
  es decisión del PM y ahora se hace desde el módulo de usuarios.
