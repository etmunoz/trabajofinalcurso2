<!--encabezado-grupo-->
> **Archivo:** `AGENTS.md`
> **Objetivo:** Puerta de entrada del repositorio: orden de lectura, límites del agente y dónde está cada cosa.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261110 1514 · **Última modificación:** 20261201
<!--/encabezado-grupo-->

# AGENTS.md · Trabajo Final · Curso 2 ("Catering Sabores de Chile")

> 🛑 **Detén cualquier generación de código y lee primero, en este orden:**
> 1. **Constitución** → [`docs/requerimientos/constitucion.md`](docs/requerimientos/constitucion.md) —
>    los principios que mandan sobre todo lo demás.
> 2. **Reglas del proyecto** → [`docs/reglas/reglas_desarrollo.md`](docs/reglas/reglas_desarrollo.md) —
>    fuente única de verdad (stack, módulos, convenciones, pruebas, seguridad, DoD).
> 3. **Contexto** → [`docs/PROPUESTA.txt`](docs/PROPUESTA.txt) (diseño del grupo), [`PLAN.md`](PLAN.md),
>    [`ROADMAP.md`](ROADMAP.md) y [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md).
> 4. **Cómo se construye software** → el **manual de ingeniería central** (ver §Reglas de ingeniería).

**Por qué existe este archivo:** es lo primero que lee quien llega (persona o IA). Sin esta puerta, las
reglas no se encuentran y no se cumplen. No lo borres.

## Límites del agente

| Nivel | Qué |
|---|---|
| **Siempre** | Escribir todo archivo de texto en **UTF-8 sin BOM**. Reportar estado con cifra + comando (reglas §7). Dejar **bitácora** (prompt/resultado/evidencia) cuando el cambio lo amerite (reglas §10). |
| **Preguntá primero** | Publicar/commitear/pushear/desplegar; borrar datos; agregar una dependencia pesada; tocar algo fuera de la carpeta del proyecto; cualquier acción sobre PostgreSQL/Redis **compartidos** (reglas §8, §3.1, Anexo D). |
| **Nunca** | Commitear un **secreto** (reglas §5). Commitear/publicar **sin pedido explícito del PM en el momento** (reglas §8). Saltarse un hook o una verificación. Escribir sobre datos reales desde una prueba (reglas §6). Modificar otro repo/proyecto sin autorización del PM. Usar **SQLite** para datos nuevos (va a PostgreSQL+InMem, reglas §3.1). `DROP`/limpieza global en la instancia compartida (Anexo D). |

**Lo mínimo que duele si se rompe (este proyecto):**
1. **Persistencia sin SQLite** → PostgreSQL primario + InMem fallback (reglas §3.1, Anexo B).
2. **Aislamiento**: puertos/servicios `tfc2-*`, rol/base `tfc2`, índice `tfc2_catering_rag`; PostgreSQL y
   Redis son **compartidos de producción** (Anexo D).
3. **El gateway es el único acceso** a los agentes (solo 127.0.0.1); correo solo a la allowlist (reglas §9).
4. **Flujo de equipo**: compañeros abren **PRs**; **Ezequiel mergea a `main` y despliega a la VPS**
   (reglas §8).

> Recomendación al PM: **no** concederle al agente permiso permanente para escribir fuera de la carpeta del
> proyecto — es el único control técnico de la regla "nunca tocar otro proyecto".

## Dónde está cada cosa
- **Constitución** (principios) → [`docs/requerimientos/constitucion.md`](docs/requerimientos/constitucion.md)
- **Reglas** → [`docs/reglas/reglas_desarrollo.md`](docs/reglas/reglas_desarrollo.md)
- **Arquitectura** (diagrama + componentes) → [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md); decisiones →
  [`docs/decisiones/`](docs/decisiones/)
- **Plan y hoja de ruta** → [`PLAN.md`](PLAN.md), [`ROADMAP.md`](ROADMAP.md),
  [`docs/MEJORAS_FUTURAS.md`](docs/MEJORAS_FUTURAS.md)
- **Diseño del caso (grupo)** → [`docs/PROPUESTA.txt`](docs/PROPUESTA.txt) y la pauta `docs/Pauta_...pdf`
- **Despliegue** → [`deploy/GUIA-DESPLIEGUE-VPS.md`](deploy/GUIA-DESPLIEGUE-VPS.md); **entorno local (Mac)** →
  [`deploy/ENTORNO-LOCAL-MAC.md`](deploy/ENTORNO-LOCAL-MAC.md)
- **Bitácora** → `prompts_ejecutados/` · `respuestas/` · `evidencias/`
- **Guion de demo** (qué mostrar al docente, y el plan B si una fuente externa cae) →
  [`docs/GUION-DEMO.md`](docs/GUION-DEMO.md)
- **Evidencia de voz** (lo único que falta de la entrega; instrucciones por sistema operativo) →
  [`docs/EVIDENCIA-DE-VOZ.md`](docs/EVIDENCIA-DE-VOZ.md)
- **Estado operativo** (qué está corriendo hoy, comprobado llamando al sistema) →
  [`evidencias/entrega/EVIDENCIAS.md`](evidencias/entrega/EVIDENCIAS.md) §Estado operativo
- **Evidencias por criterio de la pauta** → [`evidencias/entrega/EVIDENCIAS.md`](evidencias/entrega/EVIDENCIAS.md)
- **Agente principal** (router + ReAct) → [`src/agente_catering/`](src/agente_catering/) · eval → [`evals/`](evals/)
- **Aprendizajes** → [`docs/APRENDIZAJES.md`](docs/APRENDIZAJES.md)
- **Adopción del estándar** → [`docs/adopcion_ingenieria.md`](docs/adopcion_ingenieria.md)

## Reglas de ingeniería

El manual de ingeniería es **central**: vive en [`etmunoz/ingenieria`](https://github.com/etmunoz/ingenieria),
no en este repositorio. Este proyecto lo usa por **el plugin de Claude Code** `ingenieria@etmunoz`.

Instalar y actualizar: [`INSTALACION.md`](https://github.com/etmunoz/ingenieria/blob/main/INSTALACION.md).
**Actualizar el plugin de Claude Code lleva dos comandos** —`marketplace update` y después
`plugin update`—: el primero solo no cambia nada, y nada lo avisa.

**El límite, en las dos direcciones:**
- Las reglas propias de este proyecto —stack, módulos, convenciones, dominio— **no van al manual central**:
  viven en [`docs/reglas/reglas_desarrollo.md`](docs/reglas/reglas_desarrollo.md).
- Una práctica del manual equivocada o incompleta **no se corrige desde acá**: se escribe como propuesta en
  este proyecto (plantilla `propuesta_al_manual.md` del central) y el PM la lleva.
