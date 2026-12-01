<!--encabezado-grupo-->
> **Archivo:** `hooks/README.md`
> **Objetivo:** Qué son los hooks del repo y cómo activarlos.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 2143 · **Última modificación:** 20261128 2143
<!--/encabezado-grupo-->

# Hooks de git — enforcement local

Barrera **local** (en tu máquina) que aplica sola parte del DoD (`docs/reglas/reglas_desarrollo.md` §13).
No reemplaza al CI de GitHub: es la primera red, el CI es la barrera que no se puede saltar.

## Activar (una vez, tras clonar)

```bash
bash hooks/instalar.sh
```

Deja `core.hooksPath=hooks`. Desde ahí:

| Hook | Cuándo | Qué hace |
|---|---|---|
| `pre-commit` | al `git commit` | Bloquea si hay un **secreto** en el cambio (API key de Google, clave privada) o si intentas commitear `.env`, `CREDENCIALES.txt`, `CLAVE-COORDINADOR.txt` o un `*.sqlite`. |
| `pre-push`   | al `git push`   | Corre **`uv run pytest -q`** y **no deja empujar** si la suite está en rojo. |

## Límites (honestos)

- Son **locales**: cada integrante los activa en su clon (`hooks/instalar.sh`).
- Se pueden saltar con `--no-verify`. Por eso el **CI** (`.github/workflows/ci.yml`) vuelve a correr
  pruebas y escaneo de secretos en cada PR, y esa sí es obligatoria vía *branch protection*.
