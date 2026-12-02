<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0034-visor-auditoria.md`  
> **Objetivo:** Prompt de las fases 4 y 5: el visor de observabilidad y la auditoría de cambios.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Prompt 0034 — El visor y la auditoría (fases 4 y 5 de 5)

Cierre del pedido del PM del 2026-12-02: convertir el monitor en un visor de observabilidad y
trazabilidad de `sabores.etmk.cl` y `administrasabores.etmk.cl`, *"para entender el comportamiento
del agente… ver qué está lento, que se cae dentro, que servicio externo no funciona, en què parte
se pega"*. Aprobado como cinco fases, separadas en PRs; **"y sigue con la 4 y la 5"**.

Las tres primeras fases **guardaban** y no mostraban nada: un visor sin datos no sirve, y datos sin
visor no se miran. Estas dos cierran el círculo.

- **Fase 4** · las vistas: línea de tiempo por ejecución, lentitud, salud externa.
- **Fase 5** · la auditoría: quién cambió qué. Es la parte de `administrasabores` del pedido, que
  hasta ahora hacía CRUD de usuarios, allowlist, catálogo y secretos **sin dejar rastro de quién**.
