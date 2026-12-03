# --8<-- encabezado-grupo
# Archivo: tools/usuarios_bootstrap.py
# Objetivo: Dar de alta y ajustar los usuarios del sistema desde el entorno, sin cambiar claves existentes.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261202
# Última modificación: 20261203
# --8<-- fin-encabezado-grupo

"""Pone la tabla de usuarios al día a partir del entorno. **Idempotente**: correrlo dos veces no
cambia nada.

Existe porque `usuarios.seed()` solo siembra cuando la tabla está **vacía**, y la tabla ya tiene
gente. Y porque hay un caso delicado: al unificar el login de los tres sitios
(`src/canales/sesion.py`) la credencial del monitor —que vivía en `MONITOR_USER`/`MONITOR_PASS`—
tiene que pasar a ser un usuario de la tabla **conservando su clave actual**, para que el PM no
pierda el acceso al monitor en medio de la entrega.

Qué hace, en orden:

    1. `MONITOR_USER` con su `MONITOR_PASS` actual -> usuario rol `admin`, sin cambio obligatorio.
    2. `USUARIOS_ADMIN` -> sube a rol `admin` a quienes se listen (no toca sus claves).
    3. `USUARIOS_LECTORES` -> pone en rol `lector` (ve el monitor y la administracion, sin accionar)
       a quienes se listen: pensado para los profesores que revisan.
    4. `USUARIO_PRUEBA_VENDEDOR` / `USUARIO_PRUEBA_COMPRADOR` con sus claves -> usuarios de prueba.

**Nunca cambia la clave de un usuario que ya existe** (usa `usuarios.asegurar()`, no `crear()`) y
**nunca imprime una clave**: solo dice qué hizo. Si falta una variable, lo salta y lo informa.

Uso:
    uv run python -m tools.usuarios_bootstrap            # aplica
    uv run python -m tools.usuarios_bootstrap --simular  # dice qué haría, sin escribir
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config import usuarios  # noqa: E402


def _lista(crudo: str) -> list[str]:
    """Objetivo: partir una lista separada por comas. Entradas: crudo (str). Salida: list[str]."""
    return [x.strip() for x in (crudo or "").split(",") if x.strip()]


def aplicar(simular: bool = False) -> list[str]:
    """Objetivo: dejar la tabla como dice el entorno, sin tocar claves existentes.
    Entradas: simular (bool) — si True, no escribe nada.
    Salida: list[str] — las acciones (hechas o simuladas), sin ninguna clave."""
    hecho: list[str] = []

    def nota(txt: str) -> None:
        hecho.append(("[simulado] " if simular else "") + txt)

    # 1 · La credencial del monitor pasa a ser un usuario, con la MISMA clave que ya tiene.
    mon = os.environ.get("MONITOR_USER", "").strip()
    mon_clave = os.environ.get("MONITOR_PASS", "")
    if not mon or not mon_clave:
        nota("MONITOR_USER/MONITOR_PASS sin definir: no se da de alta al usuario del monitor.")
    elif usuarios.existe(mon):
        nota(f"'{mon}' ya existe: no se toca (su clave queda como esta).")
    else:
        # debe_cambiar=0: es una credencial en uso, no una clave inicial que haya que estrenar.
        if not simular:
            usuarios.asegurar(mon, mon_clave, rol="admin", debe_cambiar=0)
        nota(f"'{mon}' creado con rol admin y su clave actual (no se mostro ni se cambio).")

    # 2 y 3 · Roles por lista. Nunca se toca una clave: solo el rol.
    for var, rol, para_que in (("USUARIOS_ADMIN", "admin", "los mismos privilegios que el PM"),
                               ("USUARIOS_LECTORES", "lector", "revision: ve y no acciona")):
        for u in _lista(os.environ.get(var, "")):
            if not usuarios.existe(u):
                nota(f"'{u}' no existe en la tabla: no se puede poner en '{rol}' (crealo primero).")
                continue
            actual = next((f["rol"] for f in usuarios.listar() if f["usuario"] == u), "")
            if actual == rol:
                nota(f"'{u}' ya es {rol}.")
                continue
            if not simular:
                usuarios.cambiar_rol(u, rol)
            nota(f"'{u}' pasa de '{actual}' a '{rol}' ({para_que}); su clave no se toca.")

    # 3 · Usuarios de prueba, para ejercitar la aplicacion sin usar cuentas de personas.
    # El supervisor de prueba NO es un lujo: sin una cuenta de cada rol, la aprobacion humana no se
    # puede demostrar. Un supervisor que pide 15 % de descuento se lo aprueba solo, y el revisor ve
    # «confirmado» donde la evidencia promete «pendiente_aprobacion». Pasó: la cuenta de un
    # integrante era supervisor y el escenario E9b no mostró la aprobación.
    for var_u, var_c, rol in (("USUARIO_PRUEBA_VENDEDOR", "CLAVE_PRUEBA_VENDEDOR", "user"),
                              ("USUARIO_PRUEBA_COMPRADOR", "CLAVE_PRUEBA_COMPRADOR", "user"),
                              ("USUARIO_PRUEBA_SUPERVISOR", "CLAVE_PRUEBA_SUPERVISOR", "supervisor")):
        nombre = os.environ.get(var_u, "").strip()
        clave = os.environ.get(var_c, "")
        if not nombre or not clave:
            nota(f"{var_u}/{var_c} sin definir: no se crea ese usuario de prueba.")
            continue
        if usuarios.existe(nombre):
            nota(f"'{nombre}' ya existe: no se toca.")
            continue
        # debe_cambiar=1: la clave esta escrita en el entorno, asi que al entrar hay que estrenarla.
        if not simular:
            usuarios.asegurar(nombre, clave, rol=rol, debe_cambiar=1)
        nota(f"'{nombre}' creado con rol '{rol}' y cambio de clave obligatorio.")

    return hecho


def main(argv: list[str] | None = None) -> int:
    """Objetivo: correr el ajuste e informar. Entradas: argv. Salida: int — codigo de salida."""
    simular = "--simular" in (argv if argv is not None else sys.argv[1:])
    for linea in aplicar(simular):
        print("  ·", linea)
    print("\nEstado de la tabla (sin claves: no hay forma de verlas, se guardan con PBKDF2):")
    for f in usuarios.listar():
        pend = "debe cambiar la clave" if f["debe_cambiar"] else "clave propia"
        print(f"  {f['usuario']:<12} {f['rol']:<11} {pend}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
