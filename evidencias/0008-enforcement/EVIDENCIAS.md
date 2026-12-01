<!--encabezado-grupo-->
> **Archivo:** `evidencias/0008-enforcement/EVIDENCIAS.md`
> **Objetivo:** Registro 0008 — evidencias del enforcement (hooks + CI probados).
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 2143 · **Última modificación:** 20261128 2154
<!--/encabezado-grupo-->

# Registro 0008 · Evidencias — Enforcement (hooks + CI)

## E1 · Archivos producidos

```
hooks/pre-commit · hooks/pre-push · hooks/instalar.sh · hooks/README.md
.github/workflows/ci.yml
```

## E2 · pre-commit — bloquea un secreto plantado

```
$ (staged src/_demo_secreto.py con  clave=AIzaSyFAKE…12345)
✋ pre-commit: posible secreto en el cambio:
   1:+clave=AIzaSyFAKEfakefakefakefakefakefake12345
exit=1
```

## E3 · pre-commit — bloquea un archivo que no va al repo

```
$ (staged demoenvdir/.env)
✋ pre-commit: estos archivos no van al repo (secretos/datos):
   demoenvdir/.env
exit=1
```

## E4 · pre-commit — deja pasar un cambio benigno

```
exit(benigno)=0
```

## E5 · Escaneo de secretos (lógica del CI) — limpio sobre lo desplegable

```
✓ LIMPIO: sin firmas de secretos en el código desplegable
(se excluyen tests/ y tools/: usan API keys FALSAS para probar los guardrails)
```

## E6 · Suite (la que corre el pre-push y el CI)

```
uv run pytest -q  ->  161 passed, 10 skipped   (2026-11-28)
```

## E7 · Sintaxis de los hooks

```
bash -n hooks/pre-commit && bash -n hooks/pre-push && bash -n hooks/instalar.sh  ->  sintaxis OK
```

## E8 · Primer run del CI: rojo → verde (fix aplicado)

El primer run del workflow falló: el job `pruebas` reventaba en *collection* porque
`src/agente_meteo_mcp/graph.py` crea el modelo Gemini **al importarse** y exige `GOOGLE_API_KEY`
(en local lo tapa el `.env` que `uv run` carga; en el runner no hay `.env`). `secretos` sí pasó.

Diagnóstico reproducido clonando solo lo versionado (`git archive HEAD`) y corriendo la suite:

```
ERROR tests/test_meteo_mcp.py - pydantic ValidationError: API key required for Gemini…
```

Fix: se declara una **clave ficticia** en el job `pruebas` (`GOOGLE_API_KEY: clave-ficticia-ci`).
No es un secreto; los tests están mockeados y no llaman a la red. Verificado en el clon-CI:

```
env GOOGLE_API_KEY=clave-ficticia-ci uv run --no-env-file pytest -q  ->  161 passed, 10 skipped
```

