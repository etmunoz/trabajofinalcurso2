<!--encabezado-grupo-->
> **Archivo:** `respuestas/0024-respaldo-metno.md`  
> **Objetivo:** Resultado del registro 0024 — el respaldo de pronóstico, qué se construyó y qué falta.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261201 · **Última modificación:** 20261201
<!--/encabezado-grupo-->

# Salida 0024 — MET Norway como respaldo del pronóstico

Prompt: [`prompts_ejecutados/0024-respaldo-metno.md`](../prompts_ejecutados/0024-respaldo-metno.md) ·
Evidencia: [`evidencias/0024-respaldo-metno/`](../evidencias/0024-respaldo-metno/) ·
Decisión: [`ADR-0003`](../docs/decisiones/ADR-0003-respaldo-de-pronostico.md)

## 1 · Qué se construyó

- **`metno.py`** — pronóstico de met.no con **el mismo contrato** que `openmeteo.pronostico()`. Los
  símbolos se traducen a **códigos WMO**, así que el texto de la condición es el de siempre y la
  regla C1 sigue disparando sin tocar nada aguas abajo.
- **`fuentes.py`** — el **punto único** del clima: Open-Meteo primero, met.no de respaldo, y la
  clave `fuente` en la respuesta para que la degradación quede escrita.

El clima se pedía desde **cinco** sitios dispersos; ahora todos pasan por el mismo punto. Se dejó
fuera `tools/qa_mcp.py` a propósito: usa Open-Meteo como **control** para detectar clima inventado,
y debe seguir contrastando contra la fuente directa.

## 2 · Verificación (lo PROBADO)

**Los dos caminos, observados en producción el mismo día, sin simular nada:**

| Momento | Open-Meteo | `fuentes` eligió |
|---|---|---|
| ≈11:30 | 503 overloaded | **met.no** — con datos correctos |
| ≈11:50 (se recuperó solo) | 200 | **open-meteo** |

Suite: **285 → 309** (24 tests nuevos, herméticos).

## 3 · El bug que más importa

La primera versión daba **101,5 mm** de lluvia en un día para Mendoza. met.no entrega puntos
**horarios** que llevan `next_1_hours` **y** `next_6_hours` a la vez durante ~2,5 días (medido: 90
puntos, 59 con ambos). Sumar el de 6 h en cada uno contaba la misma ventana **seis veces**.

Lo grave no es el número: es que **habría cambiado cotizaciones reales**. Con la lluvia inflada,
C1 (carpa **obligatoria**, con costo) se habría disparado en días secos. Y es invisible —no lanza,
no rompe ningún test genérico— salvo que uno se pregunte si la cifra es *plausible*.

Corregido y fijado con un test de regresión.

## 4 · Nivel de estado (reglas §7)

**3/3** para el módulo y la cadena: probados contra la API real desde la VPS, con los dos caminos
observados y la suite medida. **0/3 en servicio**: los procesos **no** se han reiniciado, así que
siguen usando la fuente única.

> Así estaba al escribir esto. **Cerrado el mismo día en §7**: mergeado, desplegado y en servicio,
> ahora **3/3 también en servicio**. Se deja la medición original en pie porque es lo que había
> cuando se midió, no lo que uno hubiera querido que dijera.

## 5 · Pendiente

- **Reiniciar** `tfc2-langgraph`, `tfc2-api` y `tfc2-mcp` (y `tfc2-fichas` después, que se cae con
  langgraph). Es del PM.
- **`METNO_USER_AGENT` en `/etc/tfc2.env`**: hay un valor por defecto razonable en el código, pero
  conviene fijarlo con el contacto real del grupo — met.no bloquea los User-Agent genéricos.

> Las dos cosas **hechas** por el PM el mismo día. Detalle y verificación en §7.

## 6 · Lo que encontró el CI (anexo, mismo día)

El PR #9 salió **rojo**, y el fallo valía más que el check.

`tests/test_mcp_servidor_meteo.py::test_pronostico_con_la_fuente_caida_informa_sin_lanzar`
silenciaba **solo** Open-Meteo y esperaba un error. Con la cadena puesta, el test se fue al
respaldo **de verdad**: el runner de GitHub trajo el pronóstico real de Mendoza desde met.no y la
aserción falló. El archivo prometía "sin red" en su docstring y **nada lo hacía cumplir**.

Dos cosas, entonces:

1. **El test estaba viejo, no equivocado.** "La fuente caída" ya no es una fuente: ahora se prueban
   los dos casos por separado —Open-Meteo caído y el respaldo respondiendo (lo que el cambio
   compra), y **ambas** caídas, que es cuando el cliente debe recibir un error legible—.
2. **El mensaje de error mentía.** Decía «Open-Meteo no respondió» cuando para ese punto la cadena
   completa había fallado. Culpar a una fuente manda a mirar el servicio equivocado; ahora dice
   «Ninguna fuente de pronóstico respondió».

Y un `fixture` autouse (`sin_red`) corta `urlopen` en ese módulo: un doble que falte se delata
como error de red, en el test que lo olvidó, en vez de **pasar por suerte**. Porque eso es lo
incómodo del hallazgo: en el Mac ese test pasó.

**Auditoría de la suite completa**, para descartar más casos como este:

```
PYTHONPATH=… uv run pytest -q -p plugin_sin_red   ->  310 passed, 10 skipped
```

con un plugin desechable que lanza ante cualquier `urlopen` que no vaya a `127.0.0.1`. **Ninguna
otra prueba sale a internet.** Nótese que el job «Pruebas (offline)» del CI **tiene red**: lo de
"offline" es que no necesita secretos, no que la red esté cortada. La hermeticidad la tienen que
sostener los dobles.

Queda **recomendado, no hecho**: subir ese corte a `tests/conftest.py` (permitiendo `127.0.0.1`,
que dos pruebas usan contra un servidor local) para que la protección valga en todo el repo. Se
deja fuera de este PR porque cambia la infraestructura de pruebas de todo el equipo y eso merece
su propia revisión.

Suite tras el arreglo: **310 passed, 10 skipped** (`env -u PG_DSN uv run pytest -q`).

## 7 · Cierre: merge, despliegue y puesta en servicio

Todo el mismo día, 2026-12-01. Evidencia capturada ejecutando los comandos, no transcrita:
`evidencias/0024-respaldo-metno/02-puesta-en-servicio.txt`.

| Paso | Resultado |
|---|---|
| PR #9 mergeado | `b894312` en `main` |
| Código en la VPS | los **6** módulos de clima con el mismo md5 que `main` |
| Servicios | los 4 activos, 15:02:35–15:02:45 UTC |
| `METNO_USER_AGENT` | en `/etc/tfc2.env` **y en los tres procesos** (`/proc/<pid>/environ`) |
| Servidor MCP | las 3 tools respondiendo por el protocolo en `127.0.0.1:8824` |

**Nivel de estado (§7 de las reglas): 3/3, también en servicio.**

### Lo que se aprendió haciéndolo

**Reiniciar antes del rsync no hace nada, y lo parece.** El primer reinicio se corrió con el
archivo del servidor MCP todavía viejo en la VPS: los servicios levantaron limpios, sin un solo
error, y el código seguía siendo el de antes (md5 `7c2b29e0` sin moverse). `systemctl restart`
relee **el disco de la VPS**, no el repo. Como el reinicio *parece* exitoso, es un fallo que no
avisa: hay que mirar el md5, no el `is-active`. Quedó dicho en la evidencia porque es la clase de
cosa que se repite.

**Un `sudo` no cubre la redirección.** `sudo tr '\0' '\n' < /proc/<pid>/environ` falla con
*Permission denied*: la redirección la hace el shell del usuario **antes** de que sudo exista. Va
`sudo cat … | tr …`. Error mío en la instrucción que le pasé al PM, corregido ahí mismo.

### El User-Agent, verificado antes de reiniciar

Cambiar el `METNO_USER_AGENT` tiene un riesgo concreto: si queda mal formado, met.no responde
**403** y el respaldo se cae justo cuando se lo necesita — y no se notaría hasta la próxima caída
de Open-Meteo. Así que se probó el valor **contra la API real antes** del reinicio: 200 y datos
sanos. Recién entonces se reinició.

Las comillas del valor no son cosmética: lleva un `;` y paréntesis, y sin comillas cualquier
`source` del archivo lo partiría en dos comandos. `systemd` las quita al leer el `EnvironmentFile`,
y se confirmó en `/proc/<pid>/environ` que el valor llegó limpio.

### Un regalo para la demo

Open-Meteo y met.no **coinciden** en que el 2026-12-02 en Mendoza hay tormenta: 25,9 mm y 22,5 mm.
Es decir que **C1 (carpa obligatoria, con costo) dispara con datos reales**, sin armar el caso — y
en la ciudad que ya usan la eval y el guion. Anotado en `docs/GUION-DEMO.md` sería mejor que
cualquier escenario fabricado. Dos fuentes independientes de acuerdo también valida la traducción
de `symbol_code` a códigos WMO, que era la parte más frágil del respaldo.
