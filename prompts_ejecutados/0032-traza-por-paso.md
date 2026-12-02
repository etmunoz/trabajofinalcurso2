<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0032-traza-por-paso.md`  
> **Objetivo:** Prompt de la observabilidad: traza por paso y rastro de las ejecuciones que no terminan.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Prompt 0032 — Traza por paso (fases 1 y 2 de 5)

**Pedido del PM (2026-12-02):** convertir el monitor en un visor de observabilidad y trazabilidad.
Al preguntarle para qué, respondió:

> para entender el comportamiento del agente, registrar todo lo que se hace, para que cuando haya
> que mejorar haya traza completa, ver qué está lento, que se cae dentro, que servicio externo no
> funciona, en què parte se pega, etc.

Y al plan de cinco fases: **"dale con 1, 2, 3, 4, 5"**, separándolo en PRs.

**Este PR son las fases 1 y 2**, que van juntas porque la segunda es inútil sin la primera:

1. Traza por paso: qué corrió, en qué orden, cuánto tardó, si falló.
2. Que una ejecución que **no termina** deje rastro.

**El hallazgo que ordenó el plan:** hoy la traza existe **solo si la petición termina bien**. El
nodo `registrar_ejecucion` está al final del grafo, así que una excepción en medio no dejaba
ninguna fila — justo las ejecuciones que hay que investigar eran las que no dejaban rastro.
