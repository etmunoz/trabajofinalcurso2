<!--encabezado-grupo-->
> **Archivo:** `respuestas/0040-router-modificar.md`  
> **Objetivo:** Respuesta 0040: qué se cambió, por qué y la revisión §8.1/§13 previa al PR.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261203 · **Última modificación:** 20261203
<!--/encabezado-grupo-->

# Respuesta 0040 — Router `modificar` sin cotización previa, y marcas de tiempo de la traza

## Cambios
1. **§D.4** (`src/agente_catering/graph.py`, `clasificar`): si el router responde `modificar` pero no
   hay cotización a la que referirse (ni número en el texto ni cotización en el hilo), se trata como
   `cotizar`. Solo cambia la intención que se registra: en un hilo vacío `extraer_datos` ya partía sin
   datos previos. También corrige el caso M6 de la QA de Mendoza (registro 0020).
2. **`traza._ahora()`** (`src/observabilidad/traza.py`): `test_dos_marcas_de_tiempo_seguidas_no_empatan`
   fallaba en `main` en una máquina rápida, porque dos llamadas caían en el mismo microsegundo. La marca
   ahora nunca repite la anterior: le suma 1 µs, con un candado entre hilos.
3. `docs/MEJORAS_FUTURAS.md`: §D.4 queda cerrada y sale del resumen de lo abierto.

## Revisión §8.1 / DoD §13 antes de abrir el PR
| Punto | Resultado |
|---|---|
| Zona sensible | No toca PG/Redis, secretos, gateway, `deploy/` ni `guardrails`. `clasificar` solo puede pasar de `modificar` a `cotizar`. |
| Suite offline | `uv run pytest -q`: 464 passed, 10 skipped (en `main`: 1 failed, la de la traza) |
| Eval | `tools.eval_catering`: 26/26 |
| Encabezados §4.1 | Al día en los 4 archivos; el pre-commit pasa |
| Env / dependencias | Ninguna nueva |
| Docs | ARQUITECTURA no describe esta regla del router: sin cambio |
| Mecanismo §11 | `test_d4_*` (2) y la prueba de la traza, que ya existía |

## Hallazgos fuera del diff, para el PM (no se tocaron)
- **Contraseña de Redis en el repo** (`tests/test_admin_usuarios.py:390`, `deploy/README-T2.md`,
  evidencias 0007 y 0036, en el historial desde `0062944`). El escaneo de secretos del CI no la ve:
  sus firmas no incluyen URLs con credencial y excluye `tests/` y `*.md`. Hay que rotarla.
- **`src/canales/admin.py:282`**: el nombre de usuario entra en un `confirm('…')` inline. `html.escape`
  no protege dentro de JavaScript, porque el navegador decodifica `&#x27;` antes de ejecutarlo.
