<!--encabezado-grupo-->
> **Archivo:** `evidencias/0014-revision-doc-codigo/EVIDENCIAS.md`
> **Objetivo:** Registro 0014 — evidencias de la revisión de documentación-en-código.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 2252 · **Última modificación:** 20261128 2252
<!--/encabezado-grupo-->

# Registro 0014 · Evidencias — Revisión de documentación-en-código

## E1 · Conteos del verificador (AST + encabezados)

```
CÓDIGO (.py): 95 archivos
  sin encabezado-grupo: 7   (6 __init__.py + tools/qa_entrega.py)
  encabezado "incompleto": 79  -> ~70 solo por el campo Proyecto: (desajuste plantilla↔realidad)
                                   ~10 reales (falta Última modificación / Grupo / Creación)
  archivos > 500 líneas: 2   (tools/coordinador_web.py 749 [muerto] · src/canales/web.py 563)
  funciones: 676 · con docstring: 367 (54%) · formato O/E/S: 190 (28%)
  no triviales (>2 stmts) SIN docstring: 93

DOCUMENTACIÓN (.md/.txt): 120 archivos
  sin encabezado: 60  -> reales 3 (ARQUITECTURA.txt, LEAME.txt, docs/adopcion_ingenieria.md)
                         exentos 57 (41 corpus recetas, 7 docs/referencias generados,
                                     9 evidencias .txt, CLAUDE.md)
```

## E2 · Prueba del desajuste del encabezado (dos estilos reales)

```
src/api/app.py        -> Archivo/Objetivo/Grupo/Creación/Última modificación   (SIN Proyecto:)
src/catalogo/bd_catalogo.py -> Archivo/Objetivo/Proyecto/Grupo/Creación        (SIN Última modificación)
Plantilla §4.1 pide ambos (Proyecto: y Última modificación) -> ninguno de los dos estilos la cumple.
```

## E3 · Método

Verificador determinista (`git ls-files` + `ast.get_docstring` + conteo de campos del encabezado), corrido
con `uv run python`. No modificó ningún archivo del repo (revisión = reporte).
