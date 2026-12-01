<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0026-encabezados-completar.md`  
> **Objetivo:** Prompt del cierre de los encabezados §4.1 pendientes, con alcance acotado.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261201 · **Última modificación:** 20261201
<!--/encabezado-grupo-->

# Prompt 0026 — Cerrar los encabezados §4.1 pendientes

**Pedido del PM (2026-12-01), literal:**

> Para lo que falta de esto:
>
> Pendiente que dejé declarado y no resuelto: 63 archivos siguen sin los 6 campos del encabezado
> §4.1. Completé los de los documentos que toqué; el resto no, porque aplicar_encabezados.py sin
> --check reescribe también la bitácora —ya pasó, 118 archivos— y merece un PR propio con alcance
> acotado.
>
> hagamos un PR especial, acotado y efectivo y eficiente.

**Cómo se interpretó «acotado y eficiente».** No como «tocar pocos archivos» —hay que tocar 61—
sino como **una operación con una garantía verificable**: que el diff sea **puras inserciones**.
Eso es lo que permite revisar 61 archivos sin leerlos uno por uno, y es lo que faltaba la primera
vez. La eficiencia está en el modo nuevo de la herramienta, no en recortar el alcance.
