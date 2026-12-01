<!--encabezado-grupo-->
> **Archivo:** `evidencias/0006-constitucion/EVIDENCIAS.md`
> **Objetivo:** Registro 0006 — evidencias de la constitución + verificación de credenciales en vivo.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 1804 · **Última modificación:** 20261128 1804
<!--/encabezado-grupo-->

# Registro 0006 · Evidencias — Constitución + onboarding

## E1 · Archivos producidos / modificados

```
docs/requerimientos/constitucion.md   (NUEVO · P1–P4 + alcance admin)
AGENTS.md                              (constitución en orden de lectura y en el índice)
docs/adopcion_ingenieria.md            (constitución marcada hecha)
CREDENCIALES.txt                       (gitignorado · 3 URLs con claves reales; NO al repo)
prompts_ejecutados/0006-...md · respuestas/0006-...md
```

## E2 · Credenciales verificadas EN VIVO (VPS, 2026-11-28)

```
monitor 8822  -u monitor:clave-inicial            -> 200
admin   8823  (sin auth)                          -> 401
admin   8823  -u monitor:clave-inicial            -> 200   (fallback al monitor)
web     8821  /                                    -> 302   (redirige al login)
```

Fuente de las claves: `/etc/tfc2.env` del VPS (no el `.env` local, que tiene placeholders).

## E3 · Principios de la constitución (resumen)

- **P1** Todo en español (UI, agentes, errores visibles, docs).
- **P2** Simplicidad sobre sofisticación; manda la pauta.
- **P3** Validable sin leer código (compañeros + PM).
- **P4** Datos personales sin régimen especial (académico); los **secretos** sí se cuidan.
- **Alcance admin:** `administrasabores.etmk.cl` administra los usuarios de `sabores.etmk.cl`
  (+ destinatarios, config, perfiles, catálogo).

## E4 · Suite (sin cambios de código; sigue verde)

```
uv run pytest -q  ->  161 passed, 10 skipped   (2026-11-28)
```
