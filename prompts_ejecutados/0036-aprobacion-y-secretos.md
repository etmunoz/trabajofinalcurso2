<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0036-aprobacion-y-secretos.md`  
> **Objetivo:** Prompt del traslado de la aprobación y los secretos del monitor a la administración.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Prompt 0036 — El monitor observa; la administración acciona

**Dos pedidos del PM (2026-12-02), mirando las pantallas desplegadas:**

> *"La aprobación debe estar en administración, no en monitoreo, arregla eso muévelo a
> administración, por favor."*

> *"aquí también debiese poder colocarse la clave de Gemini para el caso que haya que rotarla."*

Los dos apuntan a la misma idea, y es la correcta: **el monitor observa, la administración
acciona**. Eran las dos únicas acciones que el monitor todavía tenía.

**Y en la captura que mandó apareció algo que él no estaba buscando:** la pantalla de
configuración mostraba `REDIS_URL` **en texto plano, con la contraseña del Redis embebida**, bajo
un cartel que decía *"los valores sensibles se muestran enmascarados"*.
