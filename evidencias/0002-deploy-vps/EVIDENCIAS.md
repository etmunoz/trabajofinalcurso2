<!--encabezado-grupo-->
> **Archivo:** `evidencias/0002-deploy-vps/EVIDENCIAS.md`
> **Objetivo:** Registro 0002 — evidencias del despliegue operativo en la VPS.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 1629 · **Última modificación:** 20261128 1629
<!--/encabezado-grupo-->

# Registro 0002 · Evidencias — Despliegue operativo en la VPS

Capturado el 2026-11-28 en server28 (verificación por SSH como `etmkuseretmk2`; la `API_KEY` se leyó
server-side desde `/etc/tfc2.env`, nunca se imprimió).

## E1 · Los 5 servicios `active`

```
tfc2-langgraph     active
tfc2-fichas        active
tfc2-api           active
tfc2-web           active
tfc2-monitor       active
```

## E2 · Puertos correctos en LISTEN (coinciden con /etc/tfc2.env)

```
A2A_BASE=http://127.0.0.1:2027   API_BASE=http://127.0.0.1:8820   WEB_PORT=8821   MONITOR_PORT=8822
127.0.0.1:2027  LISTEN   (tfc2-langgraph)
127.0.0.1:8820  LISTEN   (tfc2-api, gateway)
127.0.0.1:8821  LISTEN   (tfc2-web, BFF)
127.0.0.1:8822  LISTEN   (tfc2-monitor)
```

## E3 · Gateway y seguridad (API_KEY)

```
GET /salud            -> 200  {"estado":"ok"}
GET /agentes SIN clave -> 401
GET /agentes CON clave -> 200
agentes: ['agente_cocinachilena', 'agente_meteorologia', 'agente_administrador', 'meteo_mcp']
web :8821 /login -> 200
monitor :8822 /  -> 401 (Basic Auth)
```

## E4 · End-to-end: POST /consulta (ruteo real a través del coordinador)

Solicitud: *"¿Qué recetas chilenas tienes y cuánto cuesta el pastel de choclo para 10 personas?"*

```
elegido: Agente de Cocina Chilena
ruta:    ['guardia_entrada', 'supervisor', 'agente_local', 'guardia_salida']
respuesta: [Agente de Cocina Chilena] ¡Hola! Estas son las recetas chilenas que tengo disponibles …
           (Empanadas de pino, Pastel de choclo, Cazuela de vacuno, …)
```

El supervisor clasificó, delegó por A2A al agente local y la respuesta salió por la guardia de salida:
el sistema funciona de punta a punta en la VPS.

## E5 · Notas

- Persistencia: **InMem** (`PG_DSN` comentada); memoria/catálogo en SQLite heredado. Migración a
  PostgreSQL = Hito 2 del `ROADMAP.md`.
- Pendiente de acceso público: ISPConfig (`sabores.etmk.cl` → :8821, `monitorsabores.etmk.cl` → :8822).
- Higiene: se quitó un `CREDENCIALES.txt` que el primer `rsync` subió por error; el script ya lo excluye.
