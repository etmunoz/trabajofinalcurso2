<!--encabezado-grupo-->
> **Archivo:** `evidencias/0040-router-modificar/EVIDENCIAS.md`  
> **Objetivo:** Evidencia 0040: salidas de pruebas antes/después.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261203 · **Última modificación:** 20261203
<!--/encabezado-grupo-->

# Evidencia 0040

```
# main (9c2a203)
$ uv run pytest -q tests/test_traza.py
1 failed, 26 passed            # test_dos_marcas_de_tiempo_seguidas_no_empatan: 45 marcas únicas de 50

# rama fix/router-modificar-sin-cotizacion
$ uv run pytest -q
464 passed, 10 skipped
$ uv run python -m tools.eval_catering
offline: 26/26 casos con el resultado esperado
```

Prueba de §D.4 con la frase de la grabación de voz (registro 0039) y un router que siempre responde
`modificar`: `ruta = [..., 'router:cotizar', 'extraer_datos', ...]` y desenlace `pedir_dato`.
## Antes, en vivo (https://sabores.etmk.cl, `main` 9c2a203, 2026-12-03 14:45, sesiones nuevas sin cotización)

| Pregunta | Ruta | id de ejecución |
|---|---|---|
| «13 de diciembre en la comuna de pirque y al aire libre» | `router:cotizar` → `pedir_dato` | `20261203-144522-e74c4e338d70` |
| «¿Qué clima habrá en Mendoza el 05/12/2026?» | **`router:modificar`** → `pedir_dato` | `20261203-144525-2176e0c606ec` |
| «Para el 13/12/2026 en Colina, al aire libre» | **`router:modificar`** → `pedir_dato` | `20261203-144527-17280675503e` |

El LLM no es determinista: la frase de la grabación de voz esta vez salió bien, pero 2 de 3 cayeron en
`modificar` sin cotización. **Después del deploy:** repetir estas tres preguntas; se espera `router:cotizar`
en las tres.
