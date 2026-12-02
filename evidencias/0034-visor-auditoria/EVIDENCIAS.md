<!--encabezado-grupo-->
> **Archivo:** `evidencias/0034-visor-auditoria/EVIDENCIAS.md`  
> **Objetivo:** Evidencia del registro 0034 — el visor de observabilidad y la auditoría.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Evidencias 0034 — El visor y la auditoría

| # | Archivo | Qué prueba |
|---|---|---|
| 01 | [`01-visor.txt`](01-visor.txt) | Las rutas nuevas, quién ve qué contra la matriz de permisos, la línea de tiempo con datos, lo que dicen las otras tres vistas, y lo que encontró una prueba |

## Lo medido

```
rutas nuevas     ->  6 (/ejecuciones, /ejecucion, /lentitud, /externos, /auditoria y el filtro)
quién las ve     ->  admin, supervisor y lector; un `user` recibe 403
línea de tiempo  ->  12 pasos con sus ms + las 3 llamadas externas de esa ejecución
suite            ->  435 passed, 10 skipped  (venía de 406)
pruebas nuevas   ->  21
```

## Qué NO se probó, y por qué

- **No está desplegado.** Nivel de estado **0/3 en servicio**.
- **Los datos de las vistas son de ejemplo**, a propósito: llenarlas con datos reales exige uso real
  del sistema, y provocar fallos en producción para que la salud externa muestre errores sería
  irresponsable. Lo que **sí** es real es el código que las renderiza y los permisos que las
  protegen.
- **No se midió el costo de medir.** Cada paso es un INSERT; con este volumen es despreciable
  frente a una llamada de red, pero es una afirmación, no una medición.
- **La poda no corre sola.** Existe `traza.podar()` y nadie la llama; está declarado como pendiente
  en el registro y en el ADR.
