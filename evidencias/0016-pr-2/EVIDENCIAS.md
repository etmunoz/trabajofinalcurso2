<!--encabezado-grupo-->
> **Archivo:** `evidencias/0016-pr-2/EVIDENCIAS.md`
> **Objetivo:** Registro 0016 — evidencias del merge+deploy del PR #2.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 2302 · **Última modificación:** 20261128 2302
<!--/encabezado-grupo-->

# Registro 0016 · Evidencias — PR #2 (merge + deploy)

## E1 · CI del PR (head 61a7be6)

```
Pruebas (offline)   completed/success
Escaneo de secretos completed/success
```

## E2 · Merge

```
PUT /pulls/2/merge -> HTTP 200  merged=True  sha=52b88a9
git pull --ff-only -> HEAD=52b88a9
```

## E3 · Deploy + verificación en vivo

```
rsync ./ -> VPS:trabajofinalcurso2/   (exit 0, sin reinicio)
https://sabores.etmk.cl/           -> 302
https://monitorsabores.etmk.cl/    -> 401
https://administrasabores.etmk.cl/ -> 401
VPS src/api/app.py -> "# Proyecto: Trabajo Final Curso 2 — \"Catering Sabores de Chile\"."
```

## E4 · Cumplimiento tras el merge

```
.py que incumplen los 6 campos: 0 · docs reales sin encabezado: 0 · suite: 191 passed, 10 skipped
```
