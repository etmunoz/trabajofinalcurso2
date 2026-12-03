# --8<-- encabezado-grupo
# Archivo: src/config/version.py
# Objetivo: Decir qué commit está corriendo, para que nadie confunda lo subido con lo desplegado.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261203
# Última modificación: 20261203
# --8<-- fin-encabezado-grupo

"""Qué versión del código está sirviendo **ahora mismo**.

## Por qué existe

Desplegar son tres pasos —`git push`, `rsync`, `restart`— y **ninguno implica el siguiente**. Saltarse
el del medio no rompe nada: los servicios levantan contentos con el código viejo y nada avisa. Pasó
tres veces el 2026-12-03, y las tres se detectaron por casualidad, mirando un comportamiento que no
había cambiado.

La documentación no sirvió para evitarlo, porque un documento no interrumpe a nadie en el momento.
Un dato en pantalla, sí.

## De dónde sale

`.git` **no viaja a la VPS** (el rsync lo excluye), así que allá no hay a quién preguntarle. El dato
se escribe en `.version` al desplegar y viaja con el código. En local, sin ese archivo, se le
pregunta a git directamente.

Si al desplegar había cambios sin commitear, queda dicho: lo que corre **no** es exactamente ese
commit, y esconderlo sería peor que no mostrar nada.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

ARCHIVO = Path(__file__).resolve().parents[2] / ".version"
DESCONOCIDA = "desconocida"


def _de_git() -> str:
    """Objetivo: la versión según el git local, para cuando se corre desde el repositorio.
    Entradas: ninguna. Salida: str — '<hash>' o '<hash>+cambios', o DESCONOCIDA si no hay git."""
    try:
        h = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                           cwd=ARCHIVO.parent, timeout=5)
        if h.returncode != 0:
            return DESCONOCIDA
        sucio = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True,
                               cwd=ARCHIVO.parent, timeout=5).stdout.strip()
        return h.stdout.strip() + ("+cambios" if sucio else "")
    except Exception:  # noqa: BLE001 - sin git no se cae nada: se dice que no se sabe
        return DESCONOCIDA


def desplegada() -> str:
    """Objetivo: la versión que está corriendo, mirando primero el archivo que deja el despliegue.
    Entradas: ninguna. Salida: str — p. ej. 'ab97a31 · 2026-12-03 19:12' o 'desconocida'."""
    try:
        if ARCHIVO.is_file():
            t = ARCHIVO.read_text(encoding="utf-8").strip()
            if t:
                return t
    except OSError:
        pass
    return _de_git()


def corta() -> str:
    """Objetivo: solo el hash, para un pie de página angosto. Salida: str."""
    return desplegada().split(" ")[0]
