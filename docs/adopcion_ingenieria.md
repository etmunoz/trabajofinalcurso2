<!--encabezado-grupo-->
> **Archivo:** `docs/adopcion_ingenieria.md`
> **Objetivo:** Registro de la adopción del estándar de ingeniería (brecha, hallazgos, secuencia).
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 1730 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Adopción del manual de ingeniería — Trabajo Final Curso 2 ("Catering Sabores de Chile")

**Diagnóstico:** 2026-11-28 17:30 · **Revisado:** 2026-11-28 18:30 (se marcan las brechas ya cerradas)
**Rasgos del proyecto:** interfaz web · base de datos relacional (PostgreSQL, objetivo) · máquina
compartida con otros proyectos (PostgreSQL y Redis de producción) · componentes con LLM (Gemini) ·
fuentes de datos externas (Gemini, Open-Meteo, Meteosource MCP) · portado con original de referencia
(`tarea_2_curso_2`) · multiusuario · datos personales (correos/usuarios de login). **No:** contenedores,
escritorio, librería/CLI, "sin aplicación desplegable" (sí se despliega).

## Brecha medida

> ⚠️ **Esta tabla es la FOTO del 2026-11-28 17:30, no el estado de hoy.** Se deja tal cual porque
> es el diagnóstico que se midió; cambiarla borraría el punto de partida. **Qué se cerró desde
> entonces** está en la nota de §Hallazgos y en §Avance, hallazgo por hallazgo. En corto, ya
> existen: `CLAUDE.md`, `docs/reglas/reglas_desarrollo.md`, la **constitución**, la
> **especificación**, los **hooks** (`pre-commit`/`pre-push`) y el **CI** en cada PR. Sigue
> faltando: linter/type-check bloqueantes, los manuales del núcleo y la seguridad formal.

| Área | Estado (2026-11-28) | Evidencia |
|---|---|---|
| Puerta de entrada | parcial | Hay `AGENTS.md` en la raíz, pero **no hay `CLAUDE.md`**; `AGENTS.md` apunta a `docs/PROPUESTA.txt`/`docs/ARQUITECTURA.md`, **no al documento de reglas ni al manual central**. |
| Reglas | parcial | Convenciones en `CONVENCIONES.md` (raíz) y reglas de arquitectura dentro de `AGENTS.md`; **no existe `docs/reglas/reglas_desarrollo.md`** con stack/módulos/convenciones/proceso/DoD. Sin constitución ni especificación con requisitos identificados (decidido vs observado). |
| Documentación | parcial | `docs/`: `APRENDIZAJES.md`, `ARQUITECTURA.md`, `MEJORAS_FUTURAS.md`, `decisiones/ADR-0001`, `PROPUESTA.txt`, `Pauta_...pdf`. Hoja de ruta **sí** (`ROADMAP.md`). Sin `historicos/`. **Binario versionado** en `docs/` (`Pauta_...pdf`). `README.md` enlaza docs pero **sin un índice único** de documentación. |
| Manuales | falta | De los 8 del núcleo (usuario, administrador, técnico, integración, despliegue, seguridad, riesgos, resolución de problemas) existe equivalente solo de **despliegue** (`deploy/GUIA-DESPLIEGUE-VPS.md`) y parcial de **técnico** (`docs/ARQUITECTURA.md`). |
| Higiene | parcial | `.gitignore` saneado (ignora `.env`, `*.sqlite` con excepción del catálogo, `logs/`, credenciales). **Sin `core.hooksPath`** (no hay hooks pre-commit/pre-push). **Sin `ingenieria.rutas-prohibidas`** declarada. Secretos (`.env`, `CREDENCIALES.txt`) presentes localmente y **correctamente gitignored**. Hay scripts heredados de tarea_2 sin consumidor claro en este proyecto (`tools/coordinador_web.py`, `evidencia_robustez.py`, `empaquetar_entrega.py`). |
| Calidad / verificación | parcial | Suite `pytest`: **462 passed, 10 skipped** (corre **sin red**; los skip requieren `GOOGLE_API_KEY`). Una sola suite. **CI configurado** desde el 2026-11-30: GitHub Actions corre «Pruebas (offline)» y «Escaneo de secretos» en cada PR, y un hook `pre-push` corre la suite antes de cada push. Lo que sigue faltando es **linter / type-check / análisis de seguridad bloqueantes**. |
| Seguridad | falta | **Sin modelo de amenaza** ni `manual_riesgos.md` con estados. Multiusuario con roles (vendedor/supervisor, planificados) **sin matriz de autorización escrita**. Usa LLM: **no está declarado formalmente qué puede disparar el modelo** (hay guardrails en código). |

## Hallazgos, por severidad

> **Las marcas de abajo son el diagnóstico tal como se midió** (2026-11-28 17:30). Lo que ya se
> cerró después está anotado en cada hallazgo y en el avance del final del documento: los **hooks
> y el CI** se hicieron en el paso 2, y las **reglas, el puntero y la constitución** en los pasos
> 1 y 3. La **especificación** (`docs/requerimientos/especificacion.md`) también se escribió, con
> requisitos identificados y decidido-vs-observado.
>
> **Sigue abierto, al 2026-12-01:** linter/type-check bloqueantes, los manuales del núcleo y la
> seguridad formal (modelo de amenaza, matriz de autorización). Ya **no** dependen de que exista
> `agente_catering` —existe y está operativo—: son trabajo propio que no se hizo, y conviene
> decirlo así en vez de dejarlo colgando de una excusa vencida.

### Bloquean trabajo seguro
- ✅ **CERRADO** (paso 2, 2026-11-28): `hooks/pre-commit` (secretos y archivos prohibidos) +
  `hooks/pre-push` (suite) + CI en cada PR. ~~Sin hooks de git (`core.hooksPath`): no hay barrera
  automática contra secretos ni contra romper la suite al commitear.~~ El `.env` y
  `CREDENCIALES.txt` reales siguen en el working tree, correctamente gitignored.

### Cuestan tiempo cada vez
- ✅ **CERRADO** (paso 1 y 3, 2026-11-28): existen `docs/reglas/reglas_desarrollo.md`,
  `docs/requerimientos/constitucion.md` y `CLAUDE.md`; `AGENTS.md` es la puerta y lleva a ambos y al
  manual central. ~~No hay `docs/reglas/reglas_desarrollo.md`~~
- **Sin índice único de documentación** en el README: hay que recorrer `docs/` para saber qué existe.
- **Binario versionado** (`docs/Pauta_...pdf`) y **scripts heredados sin consumidor** (ruido).

### Deuda declarable
- Manuales del núcleo ausentes (se irán creando donde aporten; el proyecto aún está en fase de armado).
- ✅ **CERRADO** (Hito 2, 2026-11-28): la persistencia está en PostgreSQL+InMem sin SQLite en disco
  (store, config, usuarios y catálogo). ~~Persistencia aún en SQLite~~
- Seguridad formal (modelo de amenaza, matriz de autorización) **pendiente**. Ya no espera a
  `agente_catering`, que está operativo desde el 2026-11-30: los **controles** existen y están
  probados en vivo (401/403 por rol, guardia de entrada, L7–L9, CSRF en el monitor); lo que falta
  es el **documento** que los enumere como matriz.

## Propuestas al manual central
<se completa durante la adopción, con el formato del central; el paso 9 las filtra y el PM decide.>

## Lo que NO se va a tocar, y por qué
- La **bitácora** (`prompts_ejecutados/`, `respuestas/`, `evidencias/`) sigue su propia convención del
  grupo (registros numerados); se respeta.
- `docs/PROPUESTA.txt` es el **diseño acordado con el grupo** (fuente), no se reescribe al estándar.
- El `.env`/`CREDENCIALES.txt` locales se conservan (claves del grupo), gitignored.

## Secuencia de adopción

- [x] 0. Diagnóstico — 2026-11-28
- [x] 1. `puntero` — 2026-11-28 (`AGENTS.md` reescrito como puerta + `CLAUDE.md` → `@AGENTS.md`)
- [x] 2. `higiene` — **hooks + CI hechos** (2026-11-28): `hooks/pre-commit` (secretos) + `hooks/pre-push`
  (pytest) + `.github/workflows/ci.yml` (jobs `pruebas` y `secretos`, **verde** en `main`). **Branch
  protection: NO se aplica** — GitHub la cobra en repos privados (Pro/público). Decisión del PM: quedarse
  con **regla §8.1 + CI informativo** (el ✅/❌ se ve en cada PR pero no bloquea el merge; la barrera es la
  revisión del PM como único que mergea).
- [x] 3. `reglas` — 2026-11-28 (`docs/reglas/reglas_desarrollo.md` completo, con el flujo de equipo PR→merge→deploy y el DoD)
- [~] 4. `estructura` — **ligero** (2026-11-28): no se reorganiza (ajustado fuera), pero se adoptan dos
  convenciones: `docs/historicos/` (archivo) y `docs/manuales/` (lugar fijo de manuales), cada una con su
  README. Constitución y especificación ya viven en `docs/requerimientos/`.
- [x] 5. `readme-proyecto` — 2026-11-28 (`README.md` con **índice único de documentación**: tabla "dónde
  está cada cosa").
- [~] 6. `manuales` — carpeta `docs/manuales/` creada con el mapa de los 8 del núcleo; se crean **solo los
  que aportan** (P2). Hoy existen despliegue y técnico (fuera de la carpeta); usuario queda 🚧.
- [x] 7. `auditoria` — 2026-11-28 (herramienta **referencias cruzadas** del plugin, config calibrada en
  `referencias_cruzadas.toml`: **1050 objetos / 5507 aristas**, **5 hallazgos nuevos** media + **16 falsos
  positivos declarados**, **0 enlaces rotos**. Reporte crudo en [`docs/referencias/`](referencias/),
  consolidado en [`docs/revisiones/auditoria_codigo_20261128_2244.md`](revisiones/auditoria_codigo_20261128_2244.md)
  + lectura manual de podados en [`referencias/auditoria-codigo-muerto.md`](referencias/auditoria-codigo-muerto.md).
  Retiro de código muerto pendiente de confirmación del PM, en PR aparte).
- [ ] 8. `seguridad`
- [ ] 9. `cierre`

> **Nota de adaptación (proyecto especial, equipo de 3 con PRs):** se priorizó **reglas + puntero** para
> que los PRs de los compañeros cumplan un estándar escrito. El enforcement (hooks + CI) y los manuales
> van después.
>
> **Constitución:** `docs/requerimientos/constitucion.md` **ya existe** (2026-11-28): el PM respondió las
> cuatro preguntas (idioma español · simplicidad sobre sofisticación, manda la pauta · validable sin leer
> código por el grupo · datos personales sin régimen especial en contexto académico).
>
> **Especificación: ✅ CERRADO.** `docs/requerimientos/especificacion.md` existe, con requisitos
> identificados (`REQ-…`), origen decidido-vs-observado, estado y cómo verificar cada uno sin leer
> código. ~~queda pendiente~~
