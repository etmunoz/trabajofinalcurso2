<!--encabezado-grupo-->
> **Archivo:** `evidencias/0033-salud-externa/EVIDENCIAS.md`  
> **Objetivo:** Evidencia del registro 0033 — salud de los servicios externos.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Evidencias 0033 — Salud de los servicios externos

| # | Archivo | Qué prueba |
|---|---|---|
| 01 | [`01-salud.txt`](01-salud.txt) | Los siete terceros, la caída de Open-Meteo con su relevo **atada a la ejecución**, el resumen por servicio con %error y p95, dónde se enganchó cada uno y el bug del empate de marcas de tiempo |

## Lo medido

```
caída + relevo   ->  open-meteo error 503 y met.no ok, las dos con su id_ejecucion
resumen          ->  5 servicios, mcp-meteosource al 100 % de error, gemini con p95 9100 ms
suite            ->  406 passed, 10 skipped  (venía de 394)
pruebas nuevas   ->  11
```

## Qué NO se probó, y por qué

- **No está desplegado.** Nivel de estado **0/3 en servicio**.
- **Las cifras del resumen de §3 son fabricadas**, a propósito: mostrar el formato con datos reales
  exigiría provocar fallos en producción. La caída de §2 **sí** recorre el código real de
  `fuentes.pronostico`, con el primario sustituido por un doble que lanza 503.
- **No se midió el costo de medir.** Cada llamada externa agrega un INSERT; con el volumen de este
  proyecto es despreciable frente a una llamada de red, pero no está cuantificado.
