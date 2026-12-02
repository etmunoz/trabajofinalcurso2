<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0030-arranque-admin.md`  
> **Objetivo:** Prompt del arreglo del arranque de la app de administración tras unificar el login.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Prompt 0030 — La app de administración no arrancaba

**No hubo prompt.** Se detectó verificando el despliegue del registro 0029: `tfc2-admin` quedó en
`activating (auto-restart)` y `administrasabores.etmk.cl` devolvía **503**.

Error propio: al unificar el login (ADR-0004) se quitaron las constantes `USER`/`PASS` de
`admin.py` pero quedó una comprobación `if not (USER and PASS)` **dentro de `main()`**.
