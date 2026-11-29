#!/usr/bin/env bash
# --8<-- encabezado-grupo
# Archivo: hooks/instalar.sh
# Objetivo: Activar los hooks del repo (un comando tras clonar).
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261128
# Última modificación: 20261128
# --8<-- fin-encabezado-grupo
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
git config core.hooksPath hooks
chmod +x hooks/pre-commit hooks/pre-push 2>/dev/null || true
echo "✓ Hooks activados (core.hooksPath=hooks)."
echo "  · pre-commit  → bloquea secretos y archivos que no van al repo."
echo "  · pre-push    → corre 'uv run pytest -q' y bloquea si está en rojo."
