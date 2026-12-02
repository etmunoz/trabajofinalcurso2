<!--encabezado-grupo-->
> **Archivo:** `evidencias/0030-arranque-admin/EVIDENCIAS.md`  
> **Objetivo:** Evidencia del registro 0030 — el arranque de la app de administración.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Evidencias 0030 — Arranque de la app de administración

| # | Archivo | Qué prueba |
|---|---|---|
| 01 | [`01-arranque.txt`](01-arranque.txt) | El fallo como se vio en producción (503 y `activating` en bucle), la causa reproducida en el modo exacto del servicio, por qué 346 pruebas no lo vieron, y la prueba que faltaba |

## Lo medido

```
suite      ->  350 passed, 10 skipped  (venía de 346, todas en verde con el servicio caído)
arranque   ->  src/canales/admin.py levanta y queda sirviendo
nuevas     ->  4 pruebas de arranque (main() de admin y monitor)
```

## Qué NO prueba esto

`tests/test_arranque_servicios.py` **no** prueba qué hace la app: sustituye el servidor y nunca
atiende una petición. Prueba que **puede arrancar**, que es lo que `systemd` necesita. Lo que la app
hace lo cubren `test_admin_usuarios.py` y `test_monitor_csrf.py`.
