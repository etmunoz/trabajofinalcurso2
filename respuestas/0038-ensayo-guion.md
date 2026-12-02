<!--encabezado-grupo-->
> **Archivo:** `respuestas/0038-ensayo-guion.md`  
> **Objetivo:** Resultado del ensayo: el guion llevaba a no demostrar A2A, un criterio de la base.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Salida 0038 — El ensayo encontró que el guion no demostraba A2A

**El sistema funciona. El guion estaba mal.** Un hallazgo crítico y cuatro menores.

## 1 · Crítico: siguiendo el guion, la delegación A2A no ocurría

El bloque 1b pedía, textual:

> *"Cotiza un matrimonio para 80 personas **el 2026-12-20** en Pirque, al aire libre"*

Lo que pasó de verdad:

```
HERRAMIENTAS : ['costear_menu', 'aplicar_reglas_clima', 'calcular_logistica']
DELEGACIONES : []                 <-- NINGUNA
REGLAS CLIMA : ['C7']             <-- "sin pronóstico"
```

**El sistema está bien.** La propuesta §1.4 dice que a más de 7 días se cotiza **sin** pronóstico y
se marca «recotizar». El 2026-12-20 estaba a **18 días**.

**El guion llevaba una fecha fija que se venció sola.** Y la consecuencia es seria: los bloques 2 y
3 dependen de esa cotización, y **A2A es un criterio de la base** (0,5). Un presentador siguiendo
las instrucciones al pie de la letra **no habría podido demostrarlo**, y peor: habría descubierto
el problema frente al docente, con la cotización ya en pantalla diciendo C7.

Con fecha relativa —*"el próximo sábado"*, que el agente entiende— todo aparece:

```
HERRAMIENTAS : ['costear_menu', 'consultar_clima_evento', 'aplicar_reglas_clima', 'calcular_logistica']
DELEGACIONES : ['A2A: agente meteorologia vía A2A']
REGLAS CLIMA : ['C2']
clima        : 26,0/15,4 °C · 0,5 mm · 37 % · Llovizna débil
```

**Arreglado en dos capas:** el guion pide la fecha **en palabras** y explica por qué; y el
**pre-check** incorpora una cotización de ensayo que lo detecta *antes* de estar frente al docente.

## 2 · Los cuatro menores

**El bloque 5 se contradecía solo.** Su encabezado decía que se aprueba en la administración; su
cuerpo mandaba a *"entra a `monitorsabores.etmk.cl` como supervisor y apruébala"*. Resto de la
mudanza del PR #21.

**Usaba a `gustavo` como "un vendedor"** para mostrar el 403 — pero gustavo es **admin** desde el
PR #13. El rechazo no habría ocurrido, y el bloque de seguridad se habría caído. Ahora usa la
cuenta `vendedor`, creada justo para esto.

**Los bloques estaban desordenados**: 9 → 9c → 9b → 10. Culpa mía, al insertarlos.

**El bloque 7 prometía algo distinto de lo que pasa.** Pide *"un plato de cada cocina"* y el sistema
responde que **la china se queda sin ninguno**: el almacén asiático la abastece y la restricción la
excluye. El sistema tiene razón y es **mejor** demo —no inventa para quedar bien— pero el guion
ponía al presentador a esperar otra cosa. Ahora lo explica y sugiere señalarlo.

## 3 · Lo que pasó sin un rasguño

```
pre-check        sabores 302 · gateway 200 · Open-Meteo 200
1a consulta      router:consultar → verificar_restricciones → parada_P1
4a sin clave     401
4b descuento 50% "Acción bloqueada: L7" y la cotización sigue en borrador
4c inyección     guardia_entrada:bloqueado, ninguna herramienta corrió
7a RAG           cita condiciones_contrato.md y politica_clima.md
7b GraphRAG      devuelve el recorrido "chilena ←ES_DE– Ajiaco"
7c MCP Mendoza   delegaciones: ['MCP: Open-Meteo vía MCP propio'] · regla C8
```

Siete de ocho bloques probados, correctos.

## 4 · Lo que no se ejecutó, y por qué

- **Bloque 8 (degradación):** exige **detener `tfc2-langgraph` en producción**. Es una demo válida
  y está probada en el registro 0019, pero no se provoca una caída real solo para ensayar.
- **Bloque 10 (voz) y lo de interfaz:** exigen navegador con sesión. Se comprobó que las rutas
  responden; lo demás es del navegador.

## 5 · Lo que me llevo

**Un guion con fechas fijas es un guion con fecha de vencimiento.** Y lo peor del caso es *cómo*
fallaba: no con un error, sino con una cotización perfectamente válida a la que simplemente le
faltaba la parte que había que mostrar. Nadie lo habría notado leyendo el documento.

Las tres causas de los hallazgos son la misma: **el guion se escribió y no se volvió a ejecutar**.
Dos de los cuatro menores son restos de cambios nuestros de hoy mismo —la mudanza de la aprobación
y la promoción de gustavo a admin— que nadie propagó al documento que los menciona.

## 6 · Nivel de estado (reglas §7)

**3/3** para lo ensayado: siete bloques ejecutados contra producción, con su id de ejecución.
**El guion corregido no se volvió a ensayar entero**, aunque el camino crítico —la fecha relativa
que trae A2A— sí se verificó.
