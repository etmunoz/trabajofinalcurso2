<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0003-admin-y-publicacion-3-sitios.md`
> **Objetivo:** Registro 0003 — prompt ejecutado: app de administración (CRUD) + publicar los 3 sitios en ISPConfig.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 1652 · **Última modificación:** 20261128 1652
<!--/encabezado-grupo-->

# Registro 0003 · Prompt ejecutado — App admin + publicación de los 3 sitios

**Fecha:** 2026-11-28 · **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".

## Instrucción del usuario (lo esencial)

- «considera un sitio `administrasabores.etmk.cl` para una app que permita editar, borrar, cambiar, etc.
  todos los datos que se configuran, para que lo hagas desde ahora y dejemos los 3 sitios ok.»
- «8823 te parece» → puerto confirmado para la app admin.
- «para `administrasabores.etmk.cl` duplica las credenciales que para el monitor.»
- «quiero registrar los sitios en la configuración de ISPConfig de la VPS» → publicación guiada paso a paso.
- «dale con la bitácora 0003 y después las reglas.»

## Alcance ejecutado

1. **Construir la app de administración** `src/canales/admin.py` (:8823): CRUD de los datos configurables
   vía la capa de datos existente (Postgres-ready). Basic Auth = credenciales del monitor (fallback).
2. **Reservar e integrar el 3er servicio/sitio** en la infraestructura (unit `tfc2-admin`, env, guía).
3. **Publicar los 3 sitios en ISPConfig** con proxy + SSL Let's Encrypt + Force-HTTPS/HSTS, guiado por el
   panel web, y **verificar** cada uno por SSH.

Resultado en [`respuestas/0003-admin-y-publicacion-3-sitios.md`](../respuestas/0003-admin-y-publicacion-3-sitios.md);
evidencia en [`evidencias/0003-publicacion/EVIDENCIAS.md`](../evidencias/0003-publicacion/EVIDENCIAS.md).
