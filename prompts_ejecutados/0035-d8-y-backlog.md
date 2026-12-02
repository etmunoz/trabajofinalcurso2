<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0035-d8-y-backlog.md`  
> **Objetivo:** Prompt del cierre de D8 y del saneamiento del backlog de mejoras futuras.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Prompt 0035 — D8 y el saneamiento del backlog

**Cómo empezó.** El PM leyó tres ítems de `docs/MEJORAS_FUTURAS.md` y preguntó, uno por uno, si
estaban hechos o no:

> *"Esto lo arreglaste: D8 · `.env` LOCAL sigue siendo el de `tarea_2_curso_2`… ?????????"*
>
> *"no era que habíamos pasado la durabilidad a PosgreSQL???????"*
>
> *"y què hacemos con esto: D. Infra / hardening (heredado, aún aplica)… ????????"*
>
> *"esto sigue siendo asì como dice en las mejoras futuras: «Ideas y trabajo acordado pero no
> implementado aún…» ????????"*

Cuatro preguntas seguidas sobre el mismo documento **son el síntoma**: el backlog había dejado de
ser legible. Tenía decisiones cerradas, reglas permanentes y pendientes reales mezclados sin
distinguir, así que cada línea obligaba a averiguar si era un hueco o un registro.

Y al verificar la primera apareció algo peor que una redacción confusa: **D8 estaba abierta de
verdad**, y mientras lo estuvo, las corridas locales de este proyecto escribieron en la base de
`tarea_2_curso_2`.

**Autorizaciones del PM en el momento:** *"arregla esto tu directamente"* (D8), *"puedes resolverlo
tu de inmediato???"* (la durabilidad) y *"actualiza MEJORAS_FUTURAS.md después para que no se nos
olvide lo que ya está ok"*.
