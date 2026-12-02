<!--encabezado-grupo-->
> **Archivo:** `evidencias/0028-usuarios-unicos/EVIDENCIAS.md`  
> **Objetivo:** Evidencia del registro 0028 — usuarios únicos para los tres sitios.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Evidencias 0028 — Usuarios únicos

| # | Archivo | Qué prueba |
|---|---|---|
| 01 | [`01-pruebas.txt`](01-pruebas.txt) | La suite (310 → 342), qué cubre cada archivo de pruebas, las tres que más importan y por qué, y que ningún formulario POST quedó sin token CSRF |

## Lo medido

```
suite                      ->  342 passed, 10 skipped  (main: 310)
pruebas nuevas/reescritas  ->  33  (monitor 11 · administración 13 · script de alta 9)
CSRF en la administración  ->  14 formularios con token; 0 sin él
secretos versionados       ->  0 (las claves de prueba viven solo en .env y /etc/tfc2.env)
```

## Qué NO se probó, y por qué

- **No está desplegado.** Nivel de estado **0/3 en servicio**: el despliegue y el alta de usuarios
  los hace el PM, en el orden del §7 del registro. Si se reinicia antes de correr
  `tools/usuarios_bootstrap.py`, el monitor queda sin acceso.
- **No se verificó contra PostgreSQL real.** Las pruebas usan dobles en memoria, a propósito: la
  tabla de producción tiene cuentas de personas con claves que ellas eligieron, y una prueba que
  escriba ahí es justo lo que las reglas §6 prohíben.
- **No se tocó `src/canales/web.py`.** Ya autenticaba contra esta misma tabla, que es lo que el
  pedido buscaba. Reescribir su sesión —que funciona y está en producción— solo por compartir
  código habría sido riesgo sin beneficio; queda como mejora.
