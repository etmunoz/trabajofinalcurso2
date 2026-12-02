<!--encabezado-grupo-->
> **Archivo:** `evidencias/0038-ensayo-guion/EVIDENCIAS.md`  
> **Objetivo:** Evidencia del registro 0038 — ensayo del guion de demo contra producción.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Evidencias 0038 — Ensayo del guion

| # | Archivo | Qué prueba |
|---|---|---|
| 01 | [`01-ensayo.txt`](01-ensayo.txt) | El hallazgo crítico con sus dos corridas (fecha fija vs. relativa), los cuatro menores, y los siete bloques que pasaron bien |

## Lo medido

```
bloques ejecutados contra producción  ->  7
hallazgo crítico                      ->  1 (A2A no ocurría siguiendo el guion)
hallazgos menores                     ->  4
con fecha fija (18 días)              ->  delegaciones: []          · reglas: C7
con fecha relativa (3 días)           ->  delegaciones: A2A         · reglas: C2
```

## Qué NO se probó, y por qué

- **Bloque 8 (degradación):** exige detener `tfc2-langgraph` en producción. Está probado en el
  registro 0019 con una caída real; no se provoca otra para ensayar.
- **Bloques de interfaz y voz:** exigen un navegador con sesión iniciada. Se comprobó que las rutas
  responden, no la interacción.
- **El guion corregido no se re-ensayó entero.** Sí se verificó el camino crítico: que la fecha
  relativa trae la delegación A2A.
