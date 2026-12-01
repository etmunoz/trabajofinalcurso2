<!--encabezado-grupo-->
> **Archivo:** `evidencias/0004-postgresql/EVIDENCIAS.md`
> **Objetivo:** Registro 0004 — evidencias de la migración a PostgreSQL (sin SQLite) y el catálogo editable.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 1715 · **Última modificación:** 20261128 1715
<!--/encabezado-grupo-->

# Registro 0004 · Evidencias — Hito 2: PostgreSQL

Capturado el 2026-11-28 en server28 (verificación por SSH; `PG_DSN`/claves leídas server-side, nunca impresas).

## E1 · Backend = PostgreSQL (durable), catálogo sembrado en PG

```
PG_DSN en /etc/tfc2.env: ACTIVO (postgresql://tfc2:***@localhost:5432/tfc2)
memoria:          {'backend': 'pg', 'durable': True}
config/usuarios:  pg
catálogo:         {'ingredientes': 70, 'recetas': 40,
                   'por_cocina': {'chilena': 20, 'peruana': 10, 'china': 10}, 'backend': 'pg'}
```

## E2 · Suite hermética (InMem) — toda verde

```
pytest tests/ -q  ->  161 passed, 10 skipped
(tests/conftest.py fuerza PG_DSN="" : la suite nunca toca un PostgreSQL real)
```

## E3 · Catálogo editable (app admin, local, con credenciales)

```
/catalogo , /catalogo/receta  -> 200
POST /catalogo/ingrediente 'trufa'  -> aparece en la lista
POST /catalogo/receta 'Prueba' + /catalogo/item papa 500  -> costeo en vivo
POST /catalogo/receta/borrar 'Prueba'  -> desaparece
borrar ingrediente en uso -> rechazado ; ingrediente libre -> borrado
admin /catalogo (público)  ->  "Catálogo en PostgreSQL (pg)"
```

## E4 · Fix del nombre de receta (case-insensitive + parcial)

```
costear_receta('Pastel de choclo')  -> 'Pastel de choclo'
costear_receta('pastel de choclo')  -> 'Pastel de choclo'  (22440 CLP)
costear_receta('choclo')            -> 'Pastel de choclo'
costear_receta('sushi')             -> {'nota': 'No existe la receta «sushi».'}
```

## E5 · End-to-end en la VPS (agente leyendo de PostgreSQL)

Solicitud: *"cuánto cuesta el pastel de choclo para 10 personas?"*

```
elegido: Agente de Cocina Chilena
resp: [Agente de Cocina Chilena] Aquí tienes el desglose y el costo de preparar el pastel de choclo
      para 10 personas:  Carne molida (1.000 g): $8.000 · Trutro de pollo (750 g): $3.375 ·
      Cebolla (5 u): $1.500 · Huevo (7,5 u): $1.500 · …
```

## E6 · Servicios y sitios

```
tfc2-langgraph tfc2-fichas tfc2-api tfc2-web tfc2-monitor tfc2-admin  -> active
sabores.etmk.cl/login -> 200 ; monitorsabores.etmk.cl/ -> 401 ; administrasabores.etmk.cl/ -> 401
```
