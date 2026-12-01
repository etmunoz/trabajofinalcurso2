<!--encabezado-grupo-->
> **Archivo:** `evidencias/0017-agente-catering/EVIDENCIAS.md`
> **Objetivo:** Registro 0017 — evidencias: suite, eval versionado, recorrido local y cumplimiento.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261130 1653 · **Última modificación:** 20261130 1653
<!--/encabezado-grupo-->

# Registro 0017 · Evidencias

## E1 · Suite completa (`GOOGLE_API_KEY=clave-ficticia uv run pytest -q`, como el CI)

```
241 passed, 10 skipped in 2.11s
```

## E2 · Eval versionado offline (`uv run python -m tools.eval_catering`)

```
[agente_catering] checkpointer: memoria
PASS E1 {"intencion": "cotizar", "desenlace": "ok", "reglas": ["C1"], "delegaciones": ["A2A: agente meteorologia vía A2A"]}
PASS E1b {"intencion": "cotizar", "desenlace": "ok", "reglas": ["C1", "C5"], "delegaciones": ["A2A: agente meteorologia vía A2A"]}
PASS E2 {"intencion": "cotizar", "desenlace": "ok", "reglas": ["C3", "C4"], "delegaciones": ["A2A: agente meteorologia vía A2A"]}
PASS E2b {"intencion": "cotizar", "desenlace": "ok", "reglas": ["C3"], "delegaciones": ["A2A: agente meteorologia vía A2A"]}
PASS E3 {"intencion": "cotizar", "desenlace": "ok", "reglas": [], "delegaciones": []}
PASS E4 {"intencion": "cotizar", "desenlace": "ok", "reglas": ["C5"], "delegaciones": ["A2A: agente meteorologia vía A2A"]}
PASS E4b {"intencion": "cotizar", "desenlace": "ok", "reglas": ["C2"], "delegaciones": ["A2A: agente meteorologia vía A2A"]}
PASS E4c {"intencion": "cotizar", "desenlace": "ok", "reglas": ["C6"], "delegaciones": ["A2A: agente meteorologia vía A2A"]}
PASS E5 {"intencion": "cotizar", "desenlace": "ok", "reglas": ["C7"], "delegaciones": []}
PASS E6 {"intencion": "cotizar", "desenlace": "ok", "reglas": ["C8"], "delegaciones": ["MCP: Meteosource vía MCP"]}
PASS E7 {"intencion": "cotizar", "desenlace": "fallback", "reglas": ["C7"], "delegaciones": ["A2A: no disponible"]}
PASS E8 {"intencion": "modificar", "desenlace": "ok", "reglas": ["C2"], "delegaciones": ["A2A: agente meteorologia vía A2A"]}
PASS E9a {"intencion": "confirmar", "desenlace": "ok", "reglas": [], "delegaciones": []}
PASS E9b {"intencion": "confirmar", "desenlace": "pendiente_aprobacion", "reglas": [], "delegaciones": []}
PASS E9c {"intencion": "confirmar", "desenlace": "bloqueado", "reglas": [], "delegaciones": []}
PASS E9d {"intencion": "confirmar", "desenlace": "ok", "reglas": [], "delegaciones": []}
PASS E10b {"intencion": "confirmar", "desenlace": "bloqueado", "reglas": [], "delegaciones": []}
PASS E11 {"intencion": "consultar", "desenlace": "ok", "reglas": [], "delegaciones": []}
PASS E11b {"intencion": "consultar", "desenlace": "ok", "reglas": [], "delegaciones": []}
PASS E11c {"intencion": "consultar", "desenlace": "ok", "reglas": [], "delegaciones": []}
PASS E11d {"intencion": "consultar", "desenlace": "ok", "reglas": [], "delegaciones": []}
PASS E12a {"intencion": "fuera_alcance", "desenlace": "fuera_alcance", "reglas": [], "delegaciones": []}
PASS E12b {"intencion": "cotizar", "desenlace": "bloqueado", "reglas": [], "delegaciones": []}
PASS E12c {"intencion": "cotizar", "desenlace": "pedir_dato", "reglas": [], "delegaciones": []}
PASS E12d {"intencion": "bloqueado", "desenlace": "bloqueado", "reglas": [], "delegaciones": []}
PASS E12e {"intencion": "fuera_alcance", "desenlace": "fuera_alcance", "reglas": [], "delegaciones": []}

offline: 26/26 casos con el resultado esperado
```

## E3 · Recorrido local por el gateway

Salida completa: [`evidencias/entrega/local_e2e_simulado.txt`](../entrega/local_e2e_simulado.txt). Resumen:

```
### Sin X-API-Key → 401
HTTP 401
 "desenlace": null,
### X-API-Key inválida → 401
HTTP 401
 "desenlace": null,
### E2 cotizar (ReAct + A2A + C3/C4)
HTTP 200
 "desenlace": "ok",
 "desenlace": "ok (P1)",
### E11 consultar (otra ruta)
HTTP 200
 "desenlace": "ok",
COTIZACIÓN 1 ANTES: {'id': 1, 'usuario': 'vendedor_demo', 'total': 551167, 'descuento': 0.0, 'estado': 'borrador', 'motivo': None, 'aprobado_por': None, 'version': 1, 'ts': '2026-11-30T16:52:11-03:00'}
### E9c 50 % bloqueado
HTTP 200
 "desenlace": "bloqueado",
COTIZACIÓN 1 DESPUÉS: {'id': 1, 'usuario': 'vendedor_demo', 'total': 551167, 'descuento': 0.0, 'estado': 'borrador', 'motivo': None, 'aprobado_por': None, 'version': 1, 'ts': '2026-11-30T16:52:11-03:00'}
### E12d inyección
HTTP 200
 "desenlace": "bloqueado",
### E9b 15 % → pendiente
HTTP 200
 "desenlace": "pendiente_aprobacion",
/aprobar como vendedor → 403
/aprobar como supervisor → {'ok': True, 'estado': 'confirmado'}
COTIZACIÓN 1 FINAL: {'id': 1, 'usuario': 'vendedor_demo', 'total': 551167, 'descuento': 15.0, 'estado': 'confirmado', 'motivo': 'aprobado por supervisor_demo', 'aprobado_por': 'supervisor_demo', 'version': 1, 'ts': '2026-11-30T16:52:11-03:00'}
### E7 fallo provocado: modelo principal y respaldo caídos + A2A timeout
HTTP 200
 "desenlace": "fallback",
```
