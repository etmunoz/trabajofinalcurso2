<!--encabezado-grupo-->
> **Archivo:** `respuestas/0023-cierre-entrega.md`  
> **Objetivo:** Resultado del registro 0023 — qué se cerró del plan y qué quedó bloqueado.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261201 · **Última modificación:** 20261201
<!--/encabezado-grupo-->

# Salida 0023 — Cierre de la entrega

Prompt: [`prompts_ejecutados/0023-cierre-entrega.md`](../prompts_ejecutados/0023-cierre-entrega.md) ·
Evidencia: [`evidencias/0023-cierre/`](../evidencias/0023-cierre/)

## 1 · Correo E10 — brecha REAL encontrada, no cerrada

Era la única brecha de funcionalidad prometida, y al intentarla apareció algo peor de lo esperado:
**el canal de correo nunca ha enviado nada en producción**.

- **E10b** (bloqueo fuera de allowlist) ✅ funciona: *"Acción bloqueada: … no está en la allowlist (L9)"*.
- **E10a** (envío a la allowlist) ❌ falla: `535 5.7.8 Error: authentication failed`.

**Causa raíz:** el buzón `sabores@etmk.cl` **no existe**. La sonda RCPT contra Postfix lo confirma
sin ambigüedad, con un control al lado:

```
tarea2curso2@etmk.cl   -> 250   (buzón real de la Tarea 2)
sabores@etmk.cl        -> 550   User unknown in virtual mailbox table
noexiste-xyz@etmk.cl   -> 550   (inventado)
```

Figura en la guía de despliegue §6 como paso a realizar, pero nunca se creó en ISPConfig. El código
está bien: detecta el fallo, informa la causa y **no finge** haber enviado.

**Pendiente del PM:** crear el buzón, poner su clave en `SMTP_PASS` de `/etc/tfc2.env`, reiniciar
`tfc2-api`, y repetir E10a. Detalle en
[`01-correo-e10.txt`](../evidencias/0023-cierre/01-correo-e10.txt).

> Para la prueba se dio de alta `sabores@etmk.cl` en la allowlist —el buzón propio del proyecto—
> en vez de usar el único destinatario que había (`fabio@gnome.cl`), para no mandarle un correo de
> prueba a una persona.

## 2 · Guion de demo — hecho

[`docs/GUION-DEMO.md`](../docs/GUION-DEMO.md): nueve bloques en orden, cada uno con qué pedir, qué
mirar y qué decir si falla. No estaba prometido; se propuso por un riesgo concreto.

**El riesgo que mitiga:** todo el clima depende de Open-Meteo —Chile por A2A y Mendoza por MCP— y
el 2026-12-01 devolvió `503 {"reason":"The service is overloaded"}`. Si pasa el día de la revisión,
**ninguna regla climática se activa en vivo**. El guion abre con una comprobación de 30 segundos
que lo detecta antes, y trae un **plan B**: explicarlo como evidencia de L6 (el sistema no inventa
el clima, aplica C7 y lo deja registrado) y mostrar las reglas C1–C8 con los **8 pronósticos fijos**
del eval, que es la mitigación ya prevista en la propuesta §12.

Incluye la tabla de fallos conocidos, con el recordatorio de reiniciar `tfc2-fichas` junto a
`tfc2-langgraph` —el efecto colateral del registro 0019— y la advertencia de no mostrar el correo
hasta que el buzón exista.

## 3 · Las once carpetas §11 — hechas

`evidencias/entrega/01_dos_recorridos` … `11_control_eval`. **Son índice, no copia**: cada una
apunta al registro donde está la salida literal. Duplicar las evidencias habría creado dos
versiones que se desincronizan.

La de MCP (`09_mcp`) dice explícitamente que **no tiene evidencia propia todavía** y por qué.

## 4 · MCP — sigue bloqueado por terceros

Clave de Meteosource revocada **y** Open-Meteo caído. El servidor propio está desplegado y habla el
protocolo (registro 0022). Oportunista: en cuanto la fuente vuelva, se verifica y se re-corre
`qa_entrega.py`, cuyo E6 ya acepta ambos servidores MCP.

## 5 · Voz — del PM

No hay ningún audio ni video en `evidencias/`. Una captura no prueba que se escuchó.

## Nivel de estado (reglas §7)

**3/3** para el diagnóstico del correo: hay sonda, control y código de respuesta medidos.
**1/3** para el guion y las carpetas: es prosa verificada contra el repo (enlaces comprobados, 0
rotos), no ejecutada. **No se desplegó**: nada de este registro corre en la VPS.
