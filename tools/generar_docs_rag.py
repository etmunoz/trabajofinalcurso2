# --8<-- encabezado-grupo
# Archivo: tools/generar_docs_rag.py
# Objetivo: Generar los documentos .md del catálogo (para el RAG en Redis) desde src/catalogo/datos.py.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261128 1538
# Última modificación: 20261128
# --8<-- fin-encabezado-grupo
"""Genera un documento Markdown por receta en `data/catering/recetas/` desde la fuente única
`src/catalogo/datos.py`. Esos documentos son el **corpus del RAG** (se indexan en Redis con
`tools/cargar_rag.py`). Fuente única: si cambia `datos.py`, se regeneran los docs.

Uso:  python tools/generar_docs_rag.py
"""
from __future__ import annotations

import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src.catalogo import datos  # noqa: E402

DEST = RAIZ / "data" / "catering" / "recetas"


def _slug(nombre: str) -> str:
    s = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode()
    return "".join(c if c.isalnum() else "-" for c in s.lower()).strip("-")


def _doc(nombre: str, r: dict) -> str:
    alerg = sorted(datos.alergenos_de(nombre))
    lineas = [
        f"# {nombre}",
        "",
        f"- **Cocina:** {r['cocina']}",
        f"- **Tipo:** {r['tipo']}",
        f"- **Porciones base:** {r['porciones_base']}",
        f"- **Sensible al calor:** {'sí (pescado crudo / mayonesa / lácteo frío)' if r['sensible_calor'] else 'no'}",
        f"- **Alérgenos:** {', '.join(alerg) if alerg else 'sin alérgenos declarados'}",
        "",
        r.get("descripcion", ""),
        "",
        "## Ingredientes (cantidad por porciones base · precio referencial CLP por unidad)",
        "",
        "| Ingrediente | Cantidad | Unidad | CLP/unidad |",
        "|---|---:|---|---:|",
    ]
    for ing, cant in r["items"]:
        d = datos.INGREDIENTES.get(ing, {})
        lineas.append(f"| {ing} | {cant} | {d.get('unidad','')} | {d.get('precio_clp','')} |")
    lineas += [
        "",
        "> El costo se calcula como `cantidad × precio_unitario`, escalado por `personas / porciones_base`.",
        "> Precios referenciales/simulados en CLP.",
        "",
    ]
    return "\n".join(lineas)


def main() -> int:
    DEST.mkdir(parents=True, exist_ok=True)
    n = 0
    for nombre, r in datos.RECETAS.items():
        (DEST / f"{r['cocina']}-{_slug(nombre)}.md").write_text(_doc(nombre, r), encoding="utf-8")
        n += 1
    # índice simple por cocina (ayuda al RAG y a la navegación humana)
    idx = ["# Catálogo de recetas (catering)", ""]
    for cocina in ("chilena", "peruana", "china"):
        idx.append(f"## {cocina.capitalize()}")
        for nombre in datos.recetas_por_cocina(cocina):
            r = datos.RECETAS[nombre]
            idx.append(f"- **{nombre}** ({r['tipo']}) — {r.get('descripcion','')}")
        idx.append("")
    (DEST / "INDICE.md").write_text("\n".join(idx), encoding="utf-8")
    print(f"✓ {n} documentos de receta generados en {DEST} (+ INDICE.md).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
