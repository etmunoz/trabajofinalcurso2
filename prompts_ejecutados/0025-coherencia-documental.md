<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0025-coherencia-documental.md`  
> **Objetivo:** Prompt del barrido documental: dejar explícito en cada documento qué está operativo.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261201 · **Última modificación:** 20261201
<!--/encabezado-grupo-->

# Prompt 0025 — Coherencia documental y evidencia de voz

**Pedido del PM (2026-12-01), literal:**

> necesito dos cosas:
>
> 1. Me des un mensaje para mi grupo, para que puedan hacer la evidencia por voz, con detalle paso
>    a paso de lo que deben hacer, tanto si lo hacen desde un Mac, un Windows o un Linux.
>
> 2. arregla todos los documentos de la repo para que sean coherentes con lo que es hoy la
>    aplicaciòn, ya que hemos resuelto varias cosas, y no quiero que el auditor al leer algo lo
>    interprete como funcional sin operar, sino que explicitamente deja claro lo operativo en todos
>    los documentos que corresponda. Haz un barrido in extenso.

**Cómo se interpretó el punto 2.** El riesgo que nombra el PM tiene **dos caras**, y las dos
importan igual:

- que un documento diga «funciona» de algo que no está corriendo, y
- que un documento diga «falta verificarlo en vivo» de algo que **sí** está corriendo.

El repositorio tenía mucho más de lo segundo: documentos escritos antes del despliegue que seguían
diciendo `PLANIFICADO` del agente principal, `◐ falta verlo en vivo` de las cinco ampliaciones y
`sin evidencia propia` del MCP. Un auditor que leyera eso concluiría que el trabajo está a medias.

**Límite que se respetó.** Los documentos **fechados** —la bitácora, `docs/revisiones/`, la foto de
`adopcion_ingenieria.md`, los volcados de `docs/referencias/`— **no se reescribieron**: son
registros de lo que se midió cuando se midió. A esos se les agregó un **puntero fechado** a dónde
se cerró cada cosa. Es la misma línea que ya se había fijado al no reescribir las cifras de los
registros 0004–0006.

**Regla que se aplicó para escribir «operativo».** No se escribió en ningún documento sin haberlo
comprobado **llamando al sistema en producción** primero. El resultado de esa comprobación quedó en
`evidencias/entrega/estado_operativo_20261201.txt`.
