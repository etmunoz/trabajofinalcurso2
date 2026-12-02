<!--encabezado-grupo-->
> **Archivo:** `respuestas/0033-salud-externa.md`  
> **Objetivo:** Resultado de la fase 3: cada llamada a un tercero queda medida y resumida por servicio.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Salida 0033 — Salud de los servicios externos (fase 3 de 5)

## 1 · El resumen, que es el entregable

```
  servicio          llam  err   %err   p50    p95   ultimo error
  mcp-meteosource      3    3  100.0   300    300   does not know this API key
  gemini              10    1   10.0   420   9100   ResourceExhausted: cuota agotada
  mcp-propio           3    0    0.0   240    240   -
  open-meteo           6    0    0.0   180    180   -
  redis                1    0    0.0    35     35   -
```

Eso contesta *"qué servicio externo no funciona"* de un vistazo, y con dos cosas que un log no da:
el **porcentaje** sobre el total y el **p95**, que es donde se ve que Gemini tiene una llamada de
9 s escondida entre nueve de 420 ms.

## 2 · Dónde se enganchó, y por qué ahí

| Punto | Cubre |
|---|---|
| `fuentes.pronostico()` | **todo** el clima: es el punto único del ADR-0003, así que una envoltura cubre las cinco llamadas del sistema |
| `clima.consultar_clima()` | A2A, MCP externo y MCP propio: el punto único de la delegación |
| `graph.invocar()` | los **dos** modelos por separado |
| `correo.enviar()` | el SMTP |
| `rag.buscar()` | el Redis, **solo** con backend `redis` |

Los dos modelos van separados a propósito: así se ve si el **respaldo** se está usando seguido, que
es el síntoma de que el principal viene fallando o sin cuota — y eso no se nota mirando si "Gemini
responde".

## 3 · Tres decisiones que no son obvias

**Un 200 inútil cuenta como error.** Open-Meteo respondiendo sin días, o el MCP sin traer el día
pedido, **no lanzan**. Para el sistema son caídas: si no se contaran, la salud diría 0 % de error
mientras nadie recibe pronóstico.

**La llamada queda atada a la ejecución**, por un `ContextVar` que fija el gateway. Sin eso, la
traza de una cotización y la salud externa serían dos historias sueltas y no se podría decir *"esta
cotización tardó 9 s porque Gemini tardó 8"*. Va por contexto y no por parámetro porque
`fuentes.py`, `correo.py` y `rag.py` están a varias capas del gateway, y cambiar firmas en media
aplicación por un dato de diagnóstico no vale la pena. Si el contexto falta —un script, una carga
del RAG— **la fila se guarda igual**: se pierde el enlace, no el dato.

**Medir no cambia la degradación.** `externo()` anota el fallo y **vuelve a lanzar**: quien llamaba
tiene que seguir cayendo a MET Norway, a la réplica local o a C7. Hay prueba de eso, y es la
primera del archivo.

## 4 · El bug que cazó una prueba

El resumen ordena por `ts` para saber el **último** error de cada servicio, y la marca de tiempo
tenía **milisegundos**: dos llamadas en el mismo milisegundo empataban, el orden lo decidía el motor
y *"el último error"* podía ser el primero.

Lo encontró `test_el_ultimo_error_es_el_mas_reciente`, que registra dos errores seguidos — el caso
más simple posible. Roto el empate con microsegundos, y hay regresión que exige 50 marcas distintas
y crecientes. De paso, el corte de la poda se arma con la misma precisión: comparar una cadena con
microsegundos contra un límite con milisegundos no significa lo que parece.

## 5 · Verificación

```
env -u PG_DSN uv run pytest -q        ->  406 passed, 10 skipped   (venía de 394)
tests/test_salud_externa.py          ->  11 pruebas
```

## 6 · Nivel de estado (reglas §7)

**3/3** para el código y las pruebas. **0/3 en servicio**.

## 7 · Lo que sigue

- **Fase 4** · el visor: línea de tiempo por ejecución, lentitud, salud externa.
- **Fase 5** · auditoría de la administración: quién cambió qué.
