<!--encabezado-grupo-->
> **Archivo:** `evidencias/0013-referencias-cruzadas/EVIDENCIAS.md`
> **Objetivo:** Registro 0013 — evidencias de la auditoría de referencias cruzadas.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 2245 · **Última modificación:** 20261128 2245
<!--/encabezado-grupo-->

# Registro 0013 · Evidencias — Referencias cruzadas

## E1 · Corrida calibrada (resumen de la herramienta)

```
$ ingenieria referencias_cruzadas --config referencias_cruzadas.toml
Objetos: 1050 | Aristas: 5507 | Hallazgos nuevos: 5 | declarados: 16
```

## E2 · Inventario plausible (la herramienta SÍ miró)

```
constante 179 · documento 96 · funcion 681 · modulo 94    (repo: 95 .py, 97 .md)
ref_rota (enlaces rotos entre docs): 0
```

## E3 · Los 5 hallazgos nuevos (confianza media)

```
funcion_muerta  src/coordinador/auth.py::modo_demo
huerfano        src/integraciones/ejemplo_mcp_langgraph.py
funcion_muerta  src/integraciones/ejemplo_mcp_langgraph.py::consultar_meteosource
funcion_muerta  src/memoria/bd.py::guardar_nombre
funcion_muerta  src/memoria/bd.py::obtener_nombre
```

Verificación de "sin uso" (búsqueda en todo el repo, fuera de su definición):

```
$ grep -rnw modo_demo|guardar_nombre|obtener_nombre|consultar_meteosource  src/ tests/ tools/
(sin resultados → sin llamadas)
```

## E4 · Falsos positivos declarados (16) — no son defectos

`http.server` `do_GET/do_POST/log_message` en `web/monitor/admin` + tools, y overrides de urllib;
los 4 grafos A2A y 7 tools manuales como entrypoints. Motivo de cada uno en `referencias_cruzadas.toml`.

## E5 · Archivos generados

```
docs/referencias/{INDICE,hallazgos,modulos,api,documentos,datos}.md
docs/revisiones/auditoria_codigo_20261128_2244.md   (consolidado)
referencias_cruzadas.toml                           (config calibrada)
```

## E6 · Regla respetada

No se borró ni editó código durante la auditoría (auditar es reportar). Retiro → PR aparte con OK del PM.
