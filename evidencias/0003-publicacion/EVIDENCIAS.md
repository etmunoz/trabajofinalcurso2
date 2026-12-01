<!--encabezado-grupo-->
> **Archivo:** `evidencias/0003-publicacion/EVIDENCIAS.md`
> **Objetivo:** Registro 0003 — evidencias de la app admin y los 3 sitios publicados.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 1652 · **Última modificación:** 20261128 1652
<!--/encabezado-grupo-->

# Registro 0003 · Evidencias — App admin + 3 sitios

Capturado el 2026-11-28 (verificación por SSH; credenciales leídas server-side, nunca impresas).

## E1 · Servicio `tfc2-admin` y puerto :8823

```
systemctl is-active tfc2-admin   -> active
http://127.0.0.1:8823/  sin auth   -> 401
http://127.0.0.1:8823/  con creds  -> 200
```

## E2 · Los 3 sitios públicos (HTTPS + proxy + Force-HTTPS)

```
https://sabores.etmk.cl/login            -> 200   <title>Ingreso - Sabores de Chile</title>
http://sabores.etmk.cl/login             -> 301   -> https://...
cert: CN=sabores.etmk.cl (Let's Encrypt)

https://monitorsabores.etmk.cl/          -> 401 (sin auth) / 200 (con MONITOR_*)   <title>Monitor · Sabores de Chile</title>
http://monitorsabores.etmk.cl/           -> 301   -> https://...

https://administrasabores.etmk.cl/       -> 401 (sin auth) / 200 (con MONITOR_*)   <title>Administración · Sabores de Chile</title>
http://administrasabores.etmk.cl/        -> 301   -> https://...
```

## E3 · App admin — CRUD verificado (local, antes de desplegar)

```
vistas (con auth): / , /destinatarios , /usuarios , /config , /catalogo , /perfiles?usuario=…  -> 200
sin auth -> 401
POST /destinatarios/add 'test@etmk.cl' -> aparece en la lista (1)
POST /usuarios/add 'vendedor1' rol=vendedor -> aparece en la lista (1)
```

## E4 · Servicios en ejecución

```
tfc2-langgraph (:2027)  active
tfc2-fichas             active
tfc2-api       (:8820)  active
tfc2-web       (:8821)  active
tfc2-monitor   (:8822)  active
tfc2-admin     (:8823)  active
```
