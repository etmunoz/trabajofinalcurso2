# Hallazgos

> Generado por `scripts/referencias_cruzadas.py` (análisis estático). No editar a mano.



## funcion_muerta (28) — destino sugerido: **revisar**

> 1) Hay una superficie que deberia usarla? 2) Algun manual o test la menciona como si funcionara? 3) Existe su espejo CLI/interfaz? Recien si las tres dan que no: por que se escribio y que la dejo sin uso.

| Objeto | Confianza | Detalle |
|---|---|---|
| `src/canales/admin.py::Handler._admin` | posible | Funcion definida y nunca llamada: Handler._admin |
| `src/canales/admin.py::Handler.do_GET` | posible | Funcion definida y nunca llamada: Handler.do_GET |
| `src/canales/admin.py::Handler.do_POST` | posible | Funcion definida y nunca llamada: Handler.do_POST |
| `src/canales/admin.py::Handler.log_message` | posible | Funcion definida y nunca llamada: Handler.log_message |
| `src/canales/monitor.py::Handler.do_GET` | posible | Funcion definida y nunca llamada: Handler.do_GET |
| `src/canales/monitor.py::Handler.do_POST` | posible | Funcion definida y nunca llamada: Handler.do_POST |
| `src/canales/monitor.py::Handler.log_message` | posible | Funcion definida y nunca llamada: Handler.log_message |
| `src/canales/monitor.py::_pagina_config` | posible | Funcion definida y nunca llamada: _pagina_config |
| `src/canales/web.py::Handler.do_GET` | posible | Funcion definida y nunca llamada: Handler.do_GET |
| `src/canales/web.py::Handler.do_POST` | posible | Funcion definida y nunca llamada: Handler.do_POST |
| `src/canales/web.py::Handler.log_message` | posible | Funcion definida y nunca llamada: Handler.log_message |
| `src/coordinador/auth.py::modo_demo` | posible | Funcion definida y nunca llamada: modo_demo |
| `src/integraciones/ejemplo_mcp_langgraph.py::consultar_meteosource` | posible | Funcion definida y nunca llamada: consultar_meteosource |
| `src/integraciones/mcp_servidor_meteo.py::buscar_lugar` | posible | Funcion definida y nunca llamada: buscar_lugar |
| `src/integraciones/mcp_servidor_meteo.py::clima_historico` | posible | Funcion definida y nunca llamada: clima_historico |
| `src/integraciones/mcp_servidor_meteo.py::pronostico_diario` | posible | Funcion definida y nunca llamada: pronostico_diario |
| `src/memoria/bd.py::guardar_nombre` | posible | Funcion definida y nunca llamada: guardar_nombre |
| `src/memoria/bd.py::obtener_nombre` | posible | Funcion definida y nunca llamada: obtener_nombre |
| `tests/test_admin_usuarios.py::_NoSigue.redirect_request` | posible | Funcion definida y nunca llamada: _NoSigue.redirect_request |
| `tests/test_monitor_csrf.py::_NoSigue.redirect_request` | posible | Funcion definida y nunca llamada: _NoSigue.redirect_request |
| `tests/test_visor_observabilidad.py::_NoSigue.redirect_request` | posible | Funcion definida y nunca llamada: _NoSigue.redirect_request |
| `tools/coordinador_web.py::Handler.do_GET` | posible | Funcion definida y nunca llamada: Handler.do_GET |
| `tools/coordinador_web.py::Handler.do_POST` | posible | Funcion definida y nunca llamada: Handler.do_POST |
| `tools/coordinador_web.py::Handler.log_message` | posible | Funcion definida y nunca llamada: Handler.log_message |
| `tools/monitor_web.py::Handler.do_GET` | posible | Funcion definida y nunca llamada: Handler.do_GET |
| `tools/monitor_web.py::Handler.log_message` | posible | Funcion definida y nunca llamada: Handler.log_message |
| `tools/prueba_voz_correo.py::_SinRedireccion.redirect_request` | posible | Funcion definida y nunca llamada: _SinRedireccion.redirect_request |
| `tools/qa_entrega.py::_SinRedir.redirect_request` | posible | Funcion definida y nunca llamada: _SinRedir.redirect_request |

## constante_sin_uso (2) — destino sugerido: **revisar**

> Es parte de un contrato publico o una reserva deliberada, o quedo de un refactor? Una constante de dominio sin uso suele senalar una rama de logica que falta escribir.

| Objeto | Confianza | Detalle |
|---|---|---|
| `src/canales/sesion.py::ROLES_ADMIN` | media | Constante declarada y nunca usada: ROLES_ADMIN |
| `src/canales/sesion.py::ROLES_MONITOR` | media | Constante declarada y nunca usada: ROLES_MONITOR |