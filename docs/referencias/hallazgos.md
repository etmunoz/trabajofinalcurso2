# Hallazgos

> Generado por `scripts/referencias_cruzadas.py` (análisis estático). No editar a mano.



## huerfano (1) — destino sugerido: **revisar**

> Nadie lo importa ni lo referencia. Es un punto de entrada no declarado, o quedo suelto?

| Objeto | Confianza | Detalle |
|---|---|---|
| `src/integraciones/ejemplo_mcp_langgraph.py` | media | Modulo que nada importa ni referencia: src/integraciones/ejemplo_mcp_langgraph.py |

## funcion_muerta (20) — destino sugerido: **revisar**

> 1) Hay una superficie que deberia usarla? 2) Algun manual o test la menciona como si funcionara? 3) Existe su espejo CLI/interfaz? Recien si las tres dan que no: por que se escribio y que la dejo sin uso.

| Objeto | Confianza | Detalle |
|---|---|---|
| `src/canales/admin.py::Handler.do_GET` | posible | Funcion definida y nunca llamada: Handler.do_GET |
| `src/canales/admin.py::Handler.do_POST` | posible | Funcion definida y nunca llamada: Handler.do_POST |
| `src/canales/admin.py::Handler.log_message` | posible | Funcion definida y nunca llamada: Handler.log_message |
| `src/canales/monitor.py::Handler.do_GET` | posible | Funcion definida y nunca llamada: Handler.do_GET |
| `src/canales/monitor.py::Handler.do_POST` | posible | Funcion definida y nunca llamada: Handler.do_POST |
| `src/canales/monitor.py::Handler.log_message` | posible | Funcion definida y nunca llamada: Handler.log_message |
| `src/canales/web.py::Handler.do_GET` | posible | Funcion definida y nunca llamada: Handler.do_GET |
| `src/canales/web.py::Handler.do_POST` | posible | Funcion definida y nunca llamada: Handler.do_POST |
| `src/canales/web.py::Handler.log_message` | posible | Funcion definida y nunca llamada: Handler.log_message |
| `src/coordinador/auth.py::modo_demo` | posible | Funcion definida y nunca llamada: modo_demo |
| `src/integraciones/ejemplo_mcp_langgraph.py::consultar_meteosource` | posible | Funcion definida y nunca llamada: consultar_meteosource |
| `src/memoria/bd.py::guardar_nombre` | posible | Funcion definida y nunca llamada: guardar_nombre |
| `src/memoria/bd.py::obtener_nombre` | posible | Funcion definida y nunca llamada: obtener_nombre |
| `tools/coordinador_web.py::Handler.do_GET` | posible | Funcion definida y nunca llamada: Handler.do_GET |
| `tools/coordinador_web.py::Handler.do_POST` | posible | Funcion definida y nunca llamada: Handler.do_POST |
| `tools/coordinador_web.py::Handler.log_message` | posible | Funcion definida y nunca llamada: Handler.log_message |
| `tools/monitor_web.py::Handler.do_GET` | posible | Funcion definida y nunca llamada: Handler.do_GET |
| `tools/monitor_web.py::Handler.log_message` | posible | Funcion definida y nunca llamada: Handler.log_message |
| `tools/prueba_voz_correo.py::_SinRedireccion.redirect_request` | posible | Funcion definida y nunca llamada: _SinRedireccion.redirect_request |
| `tools/qa_entrega.py::NoRedir.redirect_request` | posible | Funcion definida y nunca llamada: NoRedir.redirect_request |