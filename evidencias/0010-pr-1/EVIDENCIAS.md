<!--encabezado-grupo-->
> **Archivo:** `evidencias/0010-pr-1/EVIDENCIAS.md`
> **Objetivo:** Registro 0010 — evidencias de la revisión §8.1 y el merge+deploy del PR #1.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 2216 · **Última modificación:** 20261128 2216
<!--/encabezado-grupo-->

# Registro 0010 · Evidencias — PR #1

## E1 · CI del head del PR (`7db6024`)

```
Escaneo de secretos    completed/success
Pruebas (offline)      completed/success
```

## E2 · Suite reproducida (clon solo-versionado, clave ficticia)

```
env GOOGLE_API_KEY=clave-ficticia-ci uv run --no-env-file pytest -q
-> 191 passed, 10 skipped
```

## E3 · Paridad de dependencias (§2.1)

```
en pyproject y NO en requirements: —
en requirements y NO en pyproject: —
total pyproject=24  requirements=24
```

## E4 · Escaneo de secretos sobre lo versionado

```
✓ limpio (los hits del grep local eran de .venv/, que el CI no escanea con git ls-files)
```

## E5 · Merge

```
PUT /pulls/1/merge -> HTTP 200  merged=True  sha=f7b0b60
git pull --ff-only -> HEAD=f7b0b60
```

## E6 · Deploy + verificación en vivo

```
rsync ./ -> VPS:trabajofinalcurso2/   (exit 0)
https://sabores.etmk.cl/           -> 302
https://monitorsabores.etmk.cl/    -> 401
https://administrasabores.etmk.cl/ -> 401
VPS admin.py -> "listar · crear/editar · borrar" (refleja el PR)
```
