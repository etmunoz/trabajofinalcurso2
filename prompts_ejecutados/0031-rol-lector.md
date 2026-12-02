<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0031-rol-lector.md`  
> **Objetivo:** Prompt del rol de revisión: ver el monitor y la administración sin accionar.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Prompt 0031 — Un rol para que los profesores revisen sin cambiar nada

**Pedido del PM (2026-12-02), literal:**

> los profesores cristobal y jose, debiesen poder entrar como usuarios que miran pero no accionan
> en el monitor y en la administración, para que puedan ver qué se construyó y que funcionan, pero
> no hacer acciones específicas que modifiquen nada.

**Lo que esto resuelve de fondo**, más allá de dos cuentas: hasta ahora el permiso era binario
—o no ves nada, o ves y además puedes aprobar pedidos y editar datos—. Y resulta que quien revisa
el trabajo es exactamente quien más necesita recorrerlo y menos debería poder tocarlo.

Así que el cambio no es "dos usuarios especiales" sino **separar ver de accionar** en los dos
sitios, y un rol `lector` que usa ese permiso.

Se interrumpió la fase 1 de la traza (registro 0032) para hacer esto primero: sin el rol, no hay
cómo mostrarle el sistema a los profesores.
