# --8<-- encabezado-grupo
# Archivo: tools/eval_catering.py
# Objetivo: CLI del eval versionado del catering: offline (pronósticos fijos) o en vivo contra el gateway.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261130
# Última modificación: 20261130
# --8<-- fin-encabezado-grupo
"""Uso:
    uv run python -m tools.eval_catering                                  # offline (sin red)
    API_KEY=... uv run python -m tools.eval_catering --vivo http://127.0.0.1:8820 [--usuario vendedor1]

Escribe `evidencias/entrega/11_control_eval/eval_<modo>_<fecha>.json` y un resumen aciertos/total.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime
from pathlib import Path


def main() -> int:
    """Objetivo: correr el eval e informar la cifra. Salida: código 0 si todo pasa."""
    if "--vivo" not in sys.argv:
        os.environ["PG_DSN"] = ""  # offline: nunca escribe en el PostgreSQL compartido
    from src.agente_catering import evaluacion  # noqa: PLC0415

    if "--vivo" in sys.argv:
        url = sys.argv[sys.argv.index("--vivo") + 1]
        usuario = sys.argv[sys.argv.index("--usuario") + 1] if "--usuario" in sys.argv else ""
        res, modo = evaluacion.ejecutar_vivo(url, os.environ.get("API_KEY", ""), usuario), "vivo"
    else:
        res, modo = evaluacion.ejecutar_offline(), "offline"
    for r in res:
        print("PASS" if r["ok"] else "FAIL", r["id"], json.dumps(r.get("obtenido") or r.get("error"), ensure_ascii=False))
    ok = sum(r["ok"] for r in res)
    print(f"\n{modo}: {ok}/{len(res)} casos con el resultado esperado")
    carpeta = Path(__file__).resolve().parents[1] / "evidencias" / "entrega" / "11_control_eval"
    carpeta.mkdir(parents=True, exist_ok=True)
    (carpeta / f"eval_{modo}_{datetime.now():%Y%m%d_%H%M}.json").write_text(
        json.dumps({"modo": modo, "aciertos": ok, "total": len(res), "casos": res}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    return 0 if ok == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
