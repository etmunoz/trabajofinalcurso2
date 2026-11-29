<!--encabezado-grupo-->
> **Archivo:** `evidencias/0008-enforcement/EVIDENCIAS.md`
> **Objetivo:** Registro 0008 — evidencias del enforcement (hooks + CI probados).
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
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
