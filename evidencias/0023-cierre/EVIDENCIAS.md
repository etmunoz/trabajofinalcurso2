<!--encabezado-grupo-->
> **Archivo:** `evidencias/0023-cierre/EVIDENCIAS.md`  
> **Objetivo:** Evidencia del registro 0023 — diagnóstico del canal de correo.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261201 · **Última modificación:** 20261201
<!--/encabezado-grupo-->

# Evidencias 0023 — Cierre de la entrega

| # | Archivo | Qué prueba |
|---|---|---|
| 01 | [`01-correo-e10.txt`](01-correo-e10.txt) | E10b bloquea ✅ · E10a falla ❌ · y la causa raíz: el buzón `sabores@etmk.cl` no existe en el servidor de correo |

## Lo medido

```
Postfix escuchando            -> 0.0.0.0:25 y 0.0.0.0:587
E10b (fuera de allowlist)     -> "Acción bloqueada … no está en la allowlist (L9)"
E10a (dentro de allowlist)    -> 535 5.7.8 Error: authentication failed
sonda RCPT sabores@etmk.cl    -> 550 User unknown in virtual mailbox table
control tarea2curso2@etmk.cl  -> 250  (existe, así que la sonda distingue)
```

## Qué NO se probó, y por qué

- **El envío exitoso sigue sin demostrarse**: depende de crear el buzón en ISPConfig, que es del PM.
- **El guion y las carpetas no se "prueban"**: se verificaron sus enlaces (0 rotos) y los
  encabezados §4.1, pero son documentación.
- **No se tocó la VPS** salvo el alta de `sabores@etmk.cl` en la allowlist, que es reversible desde
  la app de administración.
