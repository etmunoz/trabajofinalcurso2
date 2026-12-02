<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0029-clave-inicial.md`  
> **Objetivo:** Prompt del cierre del hueco: la clave inicial abría el monitor y la administración.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Prompt 0029 — La clave inicial no puede abrir el monitor ni la administración

**No hubo prompt.** Esto salió de leer la salida del alta de usuarios del registro 0028, mientras
el PM desplegaba. La línea que lo delató:

```
ezequiel     admin       debe cambiar la clave
```

El PM venía ejecutando los pasos del despliegue y ya había lanzado el reinicio. Se le avisó con la
mitigación inmediata —estrenar la clave en el chat, 30 segundos— y en paralelo se escribió el
arreglo de fondo.

**Lo que esto dice del cambio anterior:** el ADR-0004 unificó la *autenticación* de los tres sitios
pero no se revisó qué **otras** reglas de acceso tenía el chat y los otros dos no. El chat tenía
dos: el rol y el estreno de la clave. Se portó la primera y se olvidó la segunda.
