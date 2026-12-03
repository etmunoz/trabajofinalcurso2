<!--encabezado-grupo-->
> **Archivo:** `evidencias/0041-graphrag-recorrido/EVIDENCIAS.md`  
> **Objetivo:** Evidencia 0041: el filtro de alérgenos antes y después, el bloque de recorrido y las pruebas.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261203 · **Última modificación:** 20261203
<!--/encabezado-grupo-->

# Evidencia 0041

## Alérgenos pedidos sin «sin»: `grafo.consultar(["gluten","maní"], ["china"])`

```
antes  (main 9c2a203)  candidatos: ['Arroz chaufa', 'Cerdo agridulce', 'Chapsui de verduras', 'Chaufa de camarones', 'Pollo con maní', 'Pollo con verduras al wok'] · descartes: 0
después                candidatos: ['Chapsui de verduras', 'Pollo con verduras al wok'] · descartes: 8
```

## Bloque que ahora cierra la respuesta (pregunta de la demo)

```
Recorrido en el grafo:
  ✓ chilena ←ES_DE– Ajiaco (todos sus ingredientes pasan)
    – Completo italiano –SENSIBLE_A→ calor
    – Empanadas de pino –CONTIENE→ harina –TIENE_ALERGENO→ gluten
    – Leche asada –SENSIBLE_A→ calor
    – Mote con huesillo –CONTIENE→ mote –TIENE_ALERGENO→ gluten
    – Pantrucas –CONTIENE→ pancutras –TIENE_ALERGENO→ gluten
    – Sopaipillas –CONTIENE→ harina –TIENE_ALERGENO→ gluten
  ✓ peruana ←ES_DE– Arroz con pollo peruano (todos sus ingredientes pasan)
    – Ají de gallina –CONTIENE→ pan de molde –TIENE_ALERGENO→ gluten
    – Causa limeña –SENSIBLE_A→ calor
    – Ceviche –SENSIBLE_A→ calor
    – Lomo saltado –CONTIENE→ sillao –TIENE_ALERGENO→ gluten
    – Papa a la huancaína –SENSIBLE_A→ calor
    – Suspiro limeño –SENSIBLE_A→ calor
    – Tallarín saltado criollo –CONTIENE→ fideos de huevo –TIENE_ALERGENO→ gluten
  ✗ china: ningún plato cumple todas las condiciones
    – Arroz chaufa –CONTIENE→ salsa de soya –TIENE_ALERGENO→ gluten
    – Cerdo agridulce –CONTIENE→ harina –TIENE_ALERGENO→ gluten
    – Chapsui de verduras –CONTIENE→ brotes de soya –LO_PROVEE→ almacén asiático
    – Chaufa de camarones –CONTIENE→ aceite de sésamo –LO_PROVEE→ almacén asiático
    – Pollo con maní –CONTIENE→ aceite de sésamo –LO_PROVEE→ almacén asiático
    – Pollo con verduras al wok –CONTIENE→ brotes de soya –LO_PROVEE→ almacén asiático
    – Rollitos primavera –CONTIENE→ brotes de soya –LO_PROVEE→ almacén asiático
    – Sopa wantán –CONTIENE→ masa wantán –TIENE_ALERGENO→ gluten
    – … y 2 descartes más
```

## En vivo, antes del cambio (https://sabores.etmk.cl, 2026-12-03 14:52, ejecución `20261203-145252-c7faf8530229`)

La respuesta decía «*Ajiaco* (Candidato válido por el grafo)… cocina china: no se encontró ningún
plato», **sin ninguna relación** del recorrido. El registro tampoco las guarda.

## Pruebas

```
$ uv run pytest -q tests/test_catering_grafo.py -k graphrag     → 8 passed
$ uv run pytest -q                                              → 466 passed, 10 skipped
$ uv run python -m tools.eval_catering                          → offline: 26/26
```
(`test_traza.py::test_dos_marcas_de_tiempo_seguidas_no_empatan` falla de forma intermitente en
`main`; su arreglo va en el PR #25.)

**Después del deploy:** repetir la pregunta de la demo; la respuesta debe terminar con «Recorrido en el grafo».
