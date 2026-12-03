<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0040-revision-final-pauta.md`  
> **Objetivo:** Prompt de las dos pasadas de contraste con la pauta antes de entregar.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261203 · **Última modificación:** 20261203
<!--/encabezado-grupo-->

# Prompt 0040 — Contrastar la pauta con lo implementado, dos veces

**Pedido del PM, el mismo las dos veces (2026-12-02 y 2026-12-03):**

> *"necesito que revises nuevamente la solicitud `docs/Pauta_tarea_final_Curso_2.pdf` y lo que hemos
> implementado, para que cheques con las evidencias, el código los prompts y sus salidas, si ya
> estamos cumpliendo o no, y lo dejes como un reporte en work/"*

Y después: *"revisa los .md que existan, y que estén al día con respecto a lo que ya tenemos, si
algo falta o está mal, por favor, actualizarlo coherentemente."*

## Por qué dos veces

El mismo encargo repetido **no** es trabajo repetido, y conviene que quede dicho: la segunda pasada
tenía prohibido reutilizar las conclusiones de la primera. Debía mirar lo que la primera **no**
había mirado y volver a comprobar lo que se había corregido en el intertanto.

La primera encontró cuatro huecos. La segunda, con los mismos criterios, encontró tres más.

## Qué se verificó, y cómo

No se leyó documentación para resumirla. Cada criterio se comprobó en su fuente:

- **El código**, para las paradas P1–P4, el control de permisos antes de escribir y la cadena de
  resiliencia.
- **El servicio desplegado**, llamándolo: `POST /api/consulta` sin sesión → 401, y los puertos del
  gateway sin respuesta desde fuera.
- **La bitácora**, contando prompts, respuestas y carpetas de evidencia.
- **Los 349 enlaces relativos** de la documentación, uno por uno.
- **El contenido del eval**, no solo que corriera: que cada caso declare resultado esperado.

El resultado está en [`respuestas/0040-revision-final-pauta.md`](../respuestas/0040-revision-final-pauta.md)
y los dos reportes en
[`evidencias/0040-revision-final-pauta/`](../evidencias/0040-revision-final-pauta/EVIDENCIAS.md).
