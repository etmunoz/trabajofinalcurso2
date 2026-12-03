# Módulos — imports y grafo de llamadas

> Generado por `scripts/referencias_cruzadas.py` (análisis estático). No editar a mano.



## `scripts/__init__.py`

- **importa:** —
- **importado por:** —
- **funciones (0):** —

## `scripts/descubre_mcp.py`

- **importa:** `src/integraciones/mcp_langchain.py`
- **importado por:** `tests/test_descubre_mcp.py`
- **funciones (10):** `_esquema_diccionario`, `_primera_linea`, `_tipo_argumento`, `_argumentos`, `formatear_herramientas`, `_decodificar_json`, `_mostrar_respuesta`, `_primer_place_id`, `_pruebas_mcp`, `main`

## `src/__init__.py`

- **importa:** —
- **importado por:** `src/agente_catering/graph.py`, `src/agente_catering/herramientas.py`, `tools/cargar_catering.py`
- **funciones (0):** —

## `src/agente_administrador/__init__.py`

- **importa:** —
- **importado por:** `tests/test_tarea2.py`
- **funciones (0):** —

## `src/agente_administrador/graph.py`

- **importa:** `src/agente_administrador/herramientas.py`, `src/agente_administrador/prompts.py`, `src/config/__init__.py`, `src/config/bootstrap.py`
- **importado por:** —
- **funciones (0):** —

## `src/agente_administrador/herramientas.py`

- **importa:** `src/fichas.py`, `src/memoria/__init__.py`, `src/memoria/bd.py`
- **importado por:** `src/agente_administrador/graph.py`, `tests/test_agente_administrador.py`, `tests/test_tarea2.py`
- **funciones (7):** `_franja`, `_otros`, `listar_agentes`, `describir_agente`, `saludo_hora`, `preferencias_usuario`, `recordar_preferencias`

## `src/agente_administrador/prompts.py`

- **importa:** —
- **importado por:** `src/agente_administrador/graph.py`
- **funciones (0):** —

## `src/agente_catering/__init__.py`

- **importa:** —
- **importado por:** `src/agente_catering/aprobacion.py`, `src/agente_catering/evaluacion.py`, `src/agente_catering/graph.py`, `src/agente_catering/herramientas.py`, `src/api/app.py`, `src/canales/admin.py`, `src/canales/monitor.py`, `tests/test_catering_grafo.py`, `tests/test_catering_reglas.py`, `tests/test_eval_catering.py`, `tests/test_traza.py`, `tests/test_visor_observabilidad.py`, `tools/cargar_catering.py`, `tools/eval_catering.py`, `tools/evidencia_local_catering.py`
- **funciones (0):** —

## `src/agente_catering/aprobacion.py`

- **importa:** `src/agente_catering/__init__.py`, `src/agente_catering/graph.py`, `src/agente_catering/registro.py`
- **importado por:** `src/agente_catering/graph.py`, `src/api/app.py`, `tests/test_catering_grafo.py`
- **funciones (7):** `_esperar`, `_aplicar`, `aplicar_decision`, `_grafo`, `_cfg`, `solicitar`, `resolver`

## `src/agente_catering/clima.py`

- **importa:** `src/agente_catering/reglas.py`, `src/agente_meteo_mcp/herramientas.py`, `src/agente_meteorologia/__init__.py`, `src/agente_meteorologia/fuentes.py`, `src/agente_meteorologia/herramientas.py`, `src/agente_meteorologia/openmeteo.py`, `src/coordinador/__init__.py`, `src/coordinador/a2a.py`, `src/coordinador/catalogo.py`, `src/integraciones/mcp_langchain.py`, `src/observabilidad/__init__.py`, `src/observabilidad/traza.py`
- **importado por:** `src/agente_catering/evaluacion.py`, `src/agente_catering/graph.py`, `src/agente_catering/herramientas.py`, `tests/test_catering_grafo.py`, `tools/evidencia_local_catering.py`
- **funciones (10):** `_json_de`, `_dia`, `_a2a`, `_replica_local`, `_mcp_propio`, `_llamar`, `_mcp_mendoza`, `_recorrer_dias`, `_respaldo_openmeteo`, `consultar_clima`

## `src/agente_catering/evaluacion.py`

- **importa:** `src/agente_catering/__init__.py`, `src/agente_catering/clima.py`, `src/agente_catering/graph.py`, `src/agente_catering/registro.py`
- **importado por:** `tests/test_eval_catering.py`, `tools/eval_catering.py`
- **funciones (8):** `cargar_casos`, `_fechas`, `ejecutar_offline`, `_Inmediato.bind_tools`, `_Inmediato.with_structured_output`, `_pron`, `ejecutar_vivo`, `post`

## `src/agente_catering/extraccion.py`

- **importa:** `src/agente_catering/reglas.py`
- **importado por:** `src/agente_catering/graph.py`, `tests/test_catering_reglas.py`
- **funciones (6):** `_fecha`, `_lugar_desconocido`, `extraer_evento`, `extraer_pedido`, `pedido_nuevo_con_ordenes`, `faltantes`

## `src/agente_catering/grafo.py`

- **importa:** `src/agente_catering/reglas.py`, `src/catalogo/__init__.py`, `src/catalogo/bd_catalogo.py`, `src/config/__init__.py`, `src/config/almacen.py`
- **importado por:** `src/agente_catering/herramientas.py`, `tests/test_catering_grafo.py`, `tools/cargar_catering.py`
- **funciones (5):** `proveedor_de`, `construir_aristas`, `cargar`, `_adyacencia`, `consultar`

## `src/agente_catering/graph.py`

- **importa:** `src/__init__.py`, `src/agente_catering/__init__.py`, `src/agente_catering/aprobacion.py`, `src/agente_catering/clima.py`, `src/agente_catering/extraccion.py`, `src/agente_catering/herramientas.py`, `src/agente_catering/prompts.py`, `src/agente_catering/registro.py`, `src/agente_catering/reglas.py`, `src/canales/__init__.py`, `src/canales/correo.py`, `src/catalogo/__init__.py`, `src/catalogo/bd_catalogo.py`, `src/config/__init__.py`, `src/config/estado.py`, `src/coordinador/__init__.py`, `src/coordinador/guardrails.py`, `src/memoria/checkpointer.py`, `src/observabilidad/__init__.py`, `src/observabilidad/traza.py`, `src/rag/__init__.py`
- **importado por:** `src/agente_catering/aprobacion.py`, `src/agente_catering/evaluacion.py`, `src/api/app.py`, `tests/test_catering_grafo.py`, `tests/test_traza.py`, `tools/evidencia_local_catering.py`
- **funciones (30):** `_texto`, `_clp`, `_modelos_gemini`, `construir`, `llms`, `invocar`, `guardia_entrada`, `clasificar`, `respuesta_limite`, `extraer_datos`, `validar_limites`, `react_modelo`, `herramientas`, `armar_cotizacion`, `responder_consulta`, `flujo_pedido`, `registrar_ejecucion`, `guardia_salida`, `tras_entrada`, `tras_router`, `tras_validar`, `fin_react`, `tras_modelo`, `tras_herramientas`, `_marcar_cuota` … (+5)

## `src/agente_catering/herramientas.py`

- **importa:** `src/__init__.py`, `src/agente_catering/__init__.py`, `src/agente_catering/clima.py`, `src/agente_catering/grafo.py`, `src/agente_catering/reglas.py`, `src/catalogo/__init__.py`, `src/catalogo/bd_catalogo.py`, `src/rag/__init__.py`
- **importado por:** `src/agente_catering/graph.py`
- **funciones (13):** `_js`, `json_o_none`, `ultimo_resultado`, `costear`, `platos_validos`, `costear_menu`, `verificar_restricciones`, `consultar_clima_evento`, `aplicar_reglas_clima`, `calcular_logistica`, `buscar_documentos`, `buscar_grafo`, `listar_platos`

## `src/agente_catering/prompts.py`

- **importa:** —
- **importado por:** `src/agente_catering/graph.py`
- **funciones (0):** —

## `src/agente_catering/registro.py`

- **importa:** `src/config/__init__.py`, `src/config/almacen.py`
- **importado por:** `src/agente_catering/aprobacion.py`, `src/agente_catering/evaluacion.py`, `src/agente_catering/graph.py`, `src/api/app.py`, `src/canales/admin.py`, `src/canales/monitor.py`, `tests/test_catering_grafo.py`, `tests/test_traza.py`, `tests/test_visor_observabilidad.py`
- **funciones (15):** `_ahora`, `_db`, `nuevo_id_ejecucion`, `abrir_ejecucion`, `registrar_ejecucion`, `marcar_error`, `en_curso`, `_decod`, `ejecucion`, `ejecuciones`, `guardar_cotizacion`, `puede_ver`, `cotizacion`, `cambiar_estado`, `cotizaciones`

## `src/agente_catering/reglas.py`

- **importa:** —
- **importado por:** `src/agente_catering/clima.py`, `src/agente_catering/extraccion.py`, `src/agente_catering/grafo.py`, `src/agente_catering/graph.py`, `src/agente_catering/herramientas.py`, `tests/test_catering_reglas.py`
- **funciones (9):** `normalizar`, `ciudad_de`, `validar_limites`, `aplicar_reglas_clima`, `agrega`, `calcular_logistica`, `controlar_pedido`, `fuera_explicito`, `clasificar_por_palabras`

## `src/agente_cocinachilena/__init__.py`

- **importa:** —
- **importado por:** `src/agente_cocinachilena/herramientas.py`, `tests/test_bd_recetas.py`
- **funciones (0):** —

## `src/agente_cocinachilena/bd_recetas.py`

- **importa:** `src/catalogo/__init__.py`, `src/catalogo/bd_catalogo.py`
- **importado por:** `src/agente_cocinachilena/herramientas.py`, `tests/test_bd_recetas.py`
- **funciones (8):** `_ings_detalle`, `asegurar_bd`, `listar_recetas`, `ver_receta`, `costear_receta`, `clasificar`, `info_nutricional`, `recetas_por_restriccion`

## `src/agente_cocinachilena/graph.py`

- **importa:** `src/agente_cocinachilena/herramientas.py`, `src/agente_cocinachilena/prompts.py`, `src/config/__init__.py`, `src/config/bootstrap.py`
- **importado por:** —
- **funciones (0):** —

## `src/agente_cocinachilena/herramientas.py`

- **importa:** `src/agente_cocinachilena/__init__.py`, `src/agente_cocinachilena/bd_recetas.py`
- **importado por:** `src/agente_cocinachilena/graph.py`, `tests/test_bd_recetas.py`
- **funciones (5):** `listar_recetas`, `ver_receta`, `costear_receta`, `recomendar_recetas`, `info_nutricional`

## `src/agente_cocinachilena/prompts.py`

- **importa:** —
- **importado por:** `src/agente_cocinachilena/graph.py`
- **funciones (0):** —

## `src/agente_meteo_mcp/__init__.py`

- **importa:** —
- **importado por:** `tests/test_meteo_mcp.py`
- **funciones (0):** —

## `src/agente_meteo_mcp/graph.py`

- **importa:** `src/agente_meteo_mcp/herramientas.py`, `src/agente_meteo_mcp/prompts.py`
- **importado por:** `src/agente_meteo_mcp/server.py`, `tests/test_meteo_mcp.py`
- **funciones (10):** `guardia_de_entrada`, `_ruta_guardia`, `respuesta_bloqueada`, `_texto_mensaje`, `_limpiar_respuesta`, `_ultima_respuesta`, `_configuracion`, `responder`, `saltos`, `diagrama`

## `src/agente_meteo_mcp/herramientas.py`

- **importa:** `src/agente_meteorologia/__init__.py`, `src/agente_meteorologia/fuentes.py`, `src/agente_meteorologia/openmeteo.py`, `src/integraciones/mcp_langchain.py`
- **importado por:** `src/agente_catering/clima.py`, `src/agente_meteo_mcp/graph.py`, `tests/test_meteo_mcp.py`
- **funciones (6):** `_solo_place_id`, `_ejecutar_tool`, `search_places`, `get_forecast`, `get_weather_history`, `pronostico_respaldo`

## `src/agente_meteo_mcp/prompts.py`

- **importa:** —
- **importado por:** `src/agente_meteo_mcp/graph.py`, `tests/test_meteo_mcp.py`
- **funciones (0):** —

## `src/agente_meteo_mcp/server.py`

- **importa:** `src/agente_meteo_mcp/graph.py`
- **importado por:** `tests/test_meteo_mcp.py`
- **funciones (4):** `crear_tarjeta`, `crear_app`, `ficha`, `consulta`

## `src/agente_meteorologia/__init__.py`

- **importa:** —
- **importado por:** `src/agente_catering/clima.py`, `src/agente_meteo_mcp/herramientas.py`, `src/agente_meteorologia/fuentes.py`, `src/agente_meteorologia/herramientas.py`, `src/integraciones/mcp_servidor_meteo.py`, `tests/test_meteo_mcp.py`, `tests/test_metno_fuentes.py`, `tests/test_salud_externa.py`, `tests/test_tarea2.py`, `tools/qa_mcp.py`
- **funciones (0):** —

## `src/agente_meteorologia/bd_clima.py`

- **importa:** —
- **importado por:** `src/agente_meteorologia/herramientas.py`, `tests/test_tarea2.py`
- **funciones (5):** `_conn`, `guardar_pronostico`, `guardar_observado`, `pronostico_guardado`, `observado_guardado`

## `src/agente_meteorologia/ciudades.py`

- **importa:** —
- **importado por:** `src/agente_meteorologia/herramientas.py`, `tests/test_tarea2.py`
- **funciones (3):** `normalizar`, `coords`, `listado`

## `src/agente_meteorologia/fuentes.py`

- **importa:** `src/agente_meteorologia/__init__.py`, `src/agente_meteorologia/metno.py`, `src/agente_meteorologia/openmeteo.py`, `src/observabilidad/__init__.py`, `src/observabilidad/traza.py`
- **importado por:** `src/agente_catering/clima.py`, `src/agente_meteo_mcp/herramientas.py`, `src/agente_meteorologia/herramientas.py`, `src/integraciones/mcp_servidor_meteo.py`, `tests/test_metno_fuentes.py`, `tests/test_salud_externa.py`
- **funciones (1):** `pronostico`

## `src/agente_meteorologia/graph.py`

- **importa:** `src/agente_meteorologia/herramientas.py`, `src/agente_meteorologia/prompts.py`, `src/config/__init__.py`, `src/config/bootstrap.py`
- **importado por:** —
- **funciones (0):** —

## `src/agente_meteorologia/herramientas.py`

- **importa:** `src/agente_meteorologia/__init__.py`, `src/agente_meteorologia/bd_clima.py`, `src/agente_meteorologia/ciudades.py`, `src/agente_meteorologia/fuentes.py`, `src/agente_meteorologia/openmeteo.py`
- **importado por:** `src/agente_catering/clima.py`, `src/agente_meteorologia/graph.py`
- **funciones (5):** `_hoy_santiago`, `pronostico_hoy`, `pronostico_semana`, `historial_pronostico`, `comparar_pronostico_vs_real`

## `src/agente_meteorologia/metno.py`

- **importa:** `src/agente_meteorologia/openmeteo.py`
- **importado por:** `src/agente_meteorologia/fuentes.py`, `tests/test_metno_fuentes.py`
- **funciones (4):** `_wmo`, `_peor`, `_get`, `pronostico`

## `src/agente_meteorologia/openmeteo.py`

- **importa:** —
- **importado por:** `src/agente_catering/clima.py`, `src/agente_meteo_mcp/herramientas.py`, `src/agente_meteorologia/fuentes.py`, `src/agente_meteorologia/herramientas.py`, `src/agente_meteorologia/metno.py`, `src/integraciones/mcp_servidor_meteo.py`, `tests/test_meteo_mcp.py`, `tests/test_tarea2.py`, `tools/qa_mcp.py`
- **funciones (6):** `dia_semana`, `condicion`, `_get`, `geocodificar`, `pronostico`, `observado`

## `src/agente_meteorologia/prompts.py`

- **importa:** —
- **importado por:** `src/agente_meteorologia/graph.py`
- **funciones (0):** —

## `src/api/__init__.py`

- **importa:** —
- **importado por:** `tests/test_catering_grafo.py`, `tests/test_tarea2.py`, `tools/evidencia_local_catering.py`
- **funciones (0):** —

## `src/api/app.py`

- **importa:** `src/agente_catering/__init__.py`, `src/agente_catering/aprobacion.py`, `src/agente_catering/graph.py`, `src/agente_catering/registro.py`, `src/api/seguridad.py`, `src/canales/__init__.py`, `src/canales/correo.py`, `src/config/__init__.py`, `src/config/bootstrap.py`, `src/config/estado.py`, `src/config/usuarios.py`, `src/fichas.py`, `src/memoria/__init__.py`, `src/memoria/bd.py`, `src/observabilidad/__init__.py`, `src/observabilidad/traza.py`
- **importado por:** `tests/test_catering_grafo.py`, `tests/test_tarea2.py`, `tools/evidencia_local_catering.py`
- **funciones (15):** `_log_acceso`, `salud`, `estado_clave`, `agentes`, `destinatarios`, `correo_estado`, `enviar`, `mi_correo`, `registrar_correo`, `consulta`, `aprobar`, `_rol`, `listar_ejecuciones`, `ver_ejecucion`, `ver_cotizacion`

## `src/api/claves.py`

- **importa:** —
- **importado por:** `src/api/seguridad.py`, `tests/test_tarea2.py`
- **funciones (1):** `clave_valida`

## `src/api/seguridad.py`

- **importa:** `src/api/claves.py`
- **importado por:** `src/api/app.py`
- **funciones (1):** `verificar_api_key`

## `src/canales/__init__.py`

- **importa:** —
- **importado por:** `src/agente_catering/graph.py`, `src/api/app.py`, `src/canales/admin.py`, `src/canales/correo.py`, `src/canales/monitor.py`, `tests/test_admin_usuarios.py`, `tests/test_arranque_servicios.py`, `tests/test_monitor_csrf.py`, `tests/test_tarea2.py`, `tests/test_visor_observabilidad.py`
- **funciones (0):** —

## `src/canales/admin.py`

- **importa:** `src/agente_catering/__init__.py`, `src/agente_catering/registro.py`, `src/canales/__init__.py`, `src/canales/sesion.py`, `src/catalogo/__init__.py`, `src/catalogo/bd_catalogo.py`, `src/catalogo/datos.py`, `src/config/__init__.py`, `src/config/ajustes.py`, `src/config/usuarios.py`, `src/memoria/__init__.py`, `src/memoria/bd.py`, `src/observabilidad/__init__.py`, `src/observabilidad/traza.py`
- **importado por:** `tests/test_admin_usuarios.py`, `tests/test_arranque_servicios.py`
- **funciones (28):** `_campo_csrf`, `_csrf_ok`, `_es_secreto`, `_valor_sensible`, `_mask`, `_nav`, `_pagina`, `_vista_inicio`, `_vista_destinatarios`, `_aprobar_via_gateway`, `_vista_aprobaciones`, `_vista_usuarios`, `_vista_rotar_secretos`, `_vista_config`, `_vista_perfiles`, `_vista_perfil`, `_vista_catalogo`, `_vista_receta`, `Handler._responder`, `Handler._redirect`, `Handler._admin`, `Handler._puede_accionar`, `Handler._form`, `Handler.do_GET`, `Handler.do_POST` … (+3)

## `src/canales/correo.py`

- **importa:** `src/canales/__init__.py`, `src/canales/grafo_imagen.py`, `src/memoria/__init__.py`, `src/memoria/bd.py`, `src/observabilidad/__init__.py`, `src/observabilidad/traza.py`
- **importado por:** `src/agente_catering/graph.py`, `src/api/app.py`, `tests/test_tarea2.py`
- **funciones (3):** `_ruta_txt`, `componer`, `enviar`

## `src/canales/grafo_imagen.py`

- **importa:** —
- **importado por:** `src/canales/correo.py`, `tests/test_tarea2.py`
- **funciones (2):** `mermaid_coordinador`, `png_coordinador`

## `src/canales/monitor.py`

- **importa:** `src/agente_catering/__init__.py`, `src/agente_catering/registro.py`, `src/canales/__init__.py`, `src/canales/sesion.py`, `src/canales/vistas_traza.py`, `src/config/__init__.py`, `src/config/ajustes.py`, `src/config/estado.py`, `src/config/usuarios.py`, `src/memoria/__init__.py`, `src/memoria/bd.py`, `src/observabilidad/__init__.py`, `src/observabilidad/traza.py`
- **importado por:** `tests/test_arranque_servicios.py`, `tests/test_monitor_csrf.py`, `tests/test_visor_observabilidad.py`
- **funciones (18):** `_puede_accionar`, `_campo_csrf`, `_csrf_ok`, `_banner_gemini`, `_tabla`, `_seccion_catering`, `_pagina_obs`, `_pagina_panel`, `_pagina_config`, `badge`, `Handler._html`, `Handler._redirect`, `Handler._form`, `Handler._sesion`, `Handler.do_GET`, `Handler.do_POST`, `Handler.log_message`, `main`

## `src/canales/sesion.py`

- **importa:** `src/config/__init__.py`, `src/config/usuarios.py`
- **importado por:** `src/canales/admin.py`, `src/canales/monitor.py`, `tests/test_admin_usuarios.py`, `tests/test_monitor_csrf.py`, `tests/test_visor_observabilidad.py`
- **funciones (15):** `throttled`, `fallo`, `exito`, `Sesiones.__init__`, `Sesiones.nueva`, `Sesiones.usuario`, `Sesiones.cerrar`, `Sesiones.set_cookie`, `Sesiones.borrar_cookie`, `autorizado`, `debe_estrenar_clave`, `pagina_login`, `pagina_estrena_tu_clave`, `pagina_solo_lectura`, `pagina_sin_permiso`

## `src/canales/vistas_traza.py`

- **importa:** —
- **importado por:** `src/canales/monitor.py`, `tests/test_visor_observabilidad.py`
- **funciones (0):** —

## `src/canales/web.py`

- **importa:** `src/config/__init__.py`, `src/config/usuarios.py`, `src/memoria/__init__.py`, `src/memoria/bd.py`
- **importado por:** `tests/test_tarea2.py`, `tests/test_texto_hablado.py`
- **funciones (21):** `_parse_usuarios`, `_proxy`, `_throttled`, `_fallo`, `_ok_login`, `_nueva_sesion`, `_usuario_sesion`, `_pagina_login`, `_pagina_cambiar`, `_pagina_admin`, `Handler.end_headers`, `Handler._html`, `Handler._json`, `Handler._redirect`, `Handler._ruta`, `Handler._form`, `Handler._cuerpo`, `Handler.do_GET`, `Handler.do_POST`, `Handler.log_message`, `main`

## `src/catalogo/__init__.py`

- **importa:** —
- **importado por:** `src/agente_catering/grafo.py`, `src/agente_catering/graph.py`, `src/agente_catering/herramientas.py`, `src/agente_cocinachilena/bd_recetas.py`, `src/canales/admin.py`, `src/catalogo/bd_catalogo.py`, `tests/test_bd_catalogo.py`, `tools/cargar_catalogo_pg.py`, `tools/generar_docs_rag.py`
- **funciones (0):** —

## `src/catalogo/bd_catalogo.py`

- **importa:** `src/catalogo/__init__.py`, `src/catalogo/datos.py`, `src/config/__init__.py`, `src/config/almacen.py`
- **importado por:** `src/agente_catering/grafo.py`, `src/agente_catering/graph.py`, `src/agente_catering/herramientas.py`, `src/agente_cocinachilena/bd_recetas.py`, `src/canales/admin.py`, `tests/test_bd_catalogo.py`
- **funciones (15):** `_sembrar`, `_asegurar`, `_resolver`, `listar_ingredientes`, `listar_recetas`, `ver_receta`, `alergenos_de`, `costear_receta`, `resumen`, `upsert_ingrediente`, `borrar_ingrediente`, `upsert_receta`, `set_item`, `borrar_item`, `borrar_receta`

## `src/catalogo/datos.py`

- **importa:** —
- **importado por:** `src/canales/admin.py`, `src/catalogo/bd_catalogo.py`, `tools/cargar_catalogo_pg.py`, `tools/generar_docs_rag.py`
- **funciones (3):** `alergenos_de`, `recetas_por_cocina`, `resumen`

## `src/config/__init__.py`

- **importa:** —
- **importado por:** `src/agente_administrador/graph.py`, `src/agente_catering/grafo.py`, `src/agente_catering/graph.py`, `src/agente_catering/registro.py`, `src/agente_cocinachilena/graph.py`, `src/agente_meteorologia/graph.py`, `src/api/app.py`, `src/canales/admin.py`, `src/canales/monitor.py`, `src/canales/sesion.py`, `src/canales/web.py`, `src/catalogo/bd_catalogo.py`, `src/config/ajustes.py`, `src/config/bootstrap.py`, `src/config/estado.py`, `src/config/usuarios.py`, `src/coordinador/graph.py`, `src/observabilidad/traza.py`, `src/rag/rag.py`, `tests/test_config_almacen.py`, `tests/test_salud_externa.py`, `tests/test_traza.py`, `tests/test_visor_observabilidad.py`, `tools/evidencia_local_catering.py`, `tools/usuarios_bootstrap.py`
- **funciones (0):** —

## `src/config/ajustes.py`

- **importa:** `src/config/__init__.py`, `src/config/almacen.py`
- **importado por:** `src/canales/admin.py`, `src/canales/monitor.py`, `src/config/bootstrap.py`, `src/rag/rag.py`, `tests/test_config_almacen.py`
- **funciones (5):** `_ahora`, `set`, `get`, `todos`, `estados`

## `src/config/almacen.py`

- **importa:** —
- **importado por:** `src/agente_catering/grafo.py`, `src/agente_catering/registro.py`, `src/catalogo/bd_catalogo.py`, `src/config/ajustes.py`, `src/config/estado.py`, `src/config/usuarios.py`, `src/observabilidad/traza.py`, `tests/test_config_almacen.py`, `tests/test_salud_externa.py`, `tests/test_traza.py`, `tests/test_visor_observabilidad.py`
- **funciones (7):** `_mem`, `_pg_connect`, `_Db.__init__`, `_Db.execute`, `conn`, `migrar`, `backend`

## `src/config/bootstrap.py`

- **importa:** `src/config/__init__.py`, `src/config/ajustes.py`
- **importado por:** `src/agente_administrador/graph.py`, `src/agente_cocinachilena/graph.py`, `src/agente_meteorologia/graph.py`, `src/api/app.py`, `src/coordinador/graph.py`
- **funciones (0):** —

## `src/config/estado.py`

- **importa:** `src/config/__init__.py`, `src/config/almacen.py`
- **importado por:** `src/agente_catering/graph.py`, `src/api/app.py`, `src/canales/monitor.py`, `tests/test_config_almacen.py`
- **funciones (3):** `es_cuota`, `set_gemini`, `gemini`

## `src/config/usuarios.py`

- **importa:** `src/config/__init__.py`, `src/config/almacen.py`
- **importado por:** `src/api/app.py`, `src/canales/admin.py`, `src/canales/monitor.py`, `src/canales/sesion.py`, `src/canales/web.py`, `tests/test_config_almacen.py`, `tools/evidencia_local_catering.py`, `tools/usuarios_bootstrap.py`
- **funciones (17):** `_ahora`, `_hash`, `crear`, `hay_usuarios`, `seed`, `verificar`, `debe_cambiar`, `es_admin`, `rol_de`, `cambiar_clave`, `resetear_clave`, `existe`, `asegurar`, `cambiar_rol`, `eliminar`, `admins`, `listar`

## `src/coordinador/__init__.py`

- **importa:** —
- **importado por:** `src/agente_catering/clima.py`, `src/agente_catering/graph.py`, `src/coordinador/a2a.py`, `src/coordinador/catalogo.py`, `src/coordinador/graph.py`, `tests/test_ajustes_48a.py`, `tests/test_coordinador.py`, `tests/test_guardrails.py`, `tests/test_guardrails_auth_48.py`, `tests/test_interop_a2a.py`, `tests/test_interop_sendmessage_51.py`, `tests/test_resiliencia_a2a.py`, `tests/test_robustez_a2a_48.py`, `tests/test_salida_y_allowlist.py`, `tests/test_seguridad_48b.py`, `tools/configurar_fichas.py`, `tools/coordinador_web.py`, `tools/evidencia_robustez.py`
- **funciones (0):** —

## `src/coordinador/a2a.py`

- **importa:** `src/coordinador/__init__.py`, `src/coordinador/auth.py`
- **importado por:** `src/agente_catering/clima.py`, `src/coordinador/catalogo.py`, `src/coordinador/graph.py`, `tests/test_ajustes_48a.py`, `tests/test_coordinador.py`, `tests/test_guardrails_auth_48.py`, `tests/test_interop_a2a.py`, `tests/test_interop_sendmessage_51.py`, `tests/test_resiliencia_a2a.py`, `tests/test_robustez_a2a_48.py`, `tests/test_seguridad_48b.py`, `tools/configurar_fichas.py`, `tools/evidencia_robustez.py`
- **funciones (24):** `_timeout`, `ErrorA2A.__init__`, `_motivo`, `_pedir`, `_json`, `dialecto`, `_card_clasica`, `_host_privado`, `_endpoint_clasico`, `_cuerpo_message_send`, `_cuerpo_sendmessage`, `_codigo_error`, `_desanidar`, `assistant_id`, `invalidar_assistant_id`, `agent_card`, `nuevo_context_id`, `a_uuid`, `_textos`, `_texto_de_resultado`, `_d`, `enviar_mensaje`, `_post_clasico`, `_una_vez`

## `src/coordinador/auth.py`

- **importa:** —
- **importado por:** `src/coordinador/a2a.py`, `src/coordinador/graph.py`, `tests/test_guardrails_auth_48.py`, `tests/test_seguridad_48b.py`
- **funciones (10):** `_hosts_confiables`, `token_para`, `token_cliente`, `enmascarar_token`, `encabezados_auth`, `_conjunto`, `autorizar`, `validar_token`, `cargar_identidades`, `modo_demo`

## `src/coordinador/catalogo.py`

- **importa:** `src/coordinador/__init__.py`, `src/coordinador/a2a.py`, `src/fichas.py`
- **importado por:** `src/agente_catering/clima.py`, `src/coordinador/graph.py`, `tests/test_ajustes_48a.py`, `tests/test_coordinador.py`, `tests/test_resiliencia_a2a.py`, `tests/test_robustez_a2a_48.py`, `tests/test_salida_y_allowlist.py`, `tools/coordinador_web.py`, `tools/evidencia_robustez.py`, `tools/guardar_evidencias.py`
- **funciones (15):** `AgenteRemoto._clave`, `AgenteRemoto.card`, `AgenteRemoto.card_conocida`, `AgenteRemoto.estado`, `AgenteRemoto.disponibilidad`, `AgenteRemoto.disponible`, `AgenteRemoto.conocido`, `AgenteRemoto._ficha_local`, `AgenteRemoto.nombre`, `AgenteRemoto.descripcion`, `AgenteRemoto.preguntar`, `_parse_urls_agentes`, `_agentes_permitidos`, `construir_catalogo`, `texto_catalogo`

## `src/coordinador/graph.py`

- **importa:** `src/config/__init__.py`, `src/config/bootstrap.py`, `src/coordinador/__init__.py`, `src/coordinador/a2a.py`, `src/coordinador/auth.py`, `src/coordinador/catalogo.py`, `src/coordinador/guardrails.py`, `src/coordinador/prompts.py`, `src/memoria/checkpointer.py`
- **importado por:** `tests/test_coordinador.py`, `tests/test_resiliencia_a2a.py`, `tests/test_salida_y_allowlist.py`, `tools/coordinador_web.py`, `tools/evidencia_robustez.py`, `tools/guardar_evidencias.py`
- **funciones (14):** `_responder_local`, `_ultimo_texto`, `_historial_breve`, `guardia_entrada`, `_normalizar_elegido`, `_agente_previo`, `enrutar`, `consultar`, `sin_agente`, `guardia_salida`, `_rama_entrada`, `_rama`, `_checkpointer`, `_construir_grafo`

## `src/coordinador/guardrails.py`

- **importa:** —
- **importado por:** `src/agente_catering/graph.py`, `src/coordinador/graph.py`, `tests/test_ajustes_48a.py`, `tests/test_guardrails.py`, `tests/test_guardrails_auth_48.py`, `tests/test_salida_y_allowlist.py`, `tools/evidencia_robustez.py`
- **funciones (13):** `_deleet`, `_rot13`, `_b64_decodificado`, `_variantes`, `_hay_inyeccion`, `normalizar`, `registrar_evento`, `revisar_entrada`, `redactar_secretos`, `revisar_salida`, `es_instruccion_remota`, `sanear_respuesta_remota`, `evaluar_respuesta_remota`

## `src/coordinador/prompts.py`

- **importa:** —
- **importado por:** `src/coordinador/graph.py`
- **funciones (0):** —

## `src/fichas.py`

- **importa:** —
- **importado por:** `src/agente_administrador/herramientas.py`, `src/api/app.py`, `src/coordinador/catalogo.py`, `tests/test_tarea2.py`, `tools/configurar_fichas.py`, `tools/evidencia_robustez.py`
- **funciones (0):** —

## `src/integraciones/__init__.py`

- **importa:** —
- **importado por:** `tests/test_mcp_servidor_meteo.py`
- **funciones (0):** —

## `src/integraciones/ejemplo_mcp_langgraph.py`

- **importa:** `src/integraciones/mcp_langchain.py`
- **importado por:** —
- **funciones (2):** `herramientas_meteosource`, `consultar_meteosource`

## `src/integraciones/mcp_langchain.py`

- **importa:** —
- **importado por:** `scripts/descubre_mcp.py`, `src/agente_catering/clima.py`, `src/agente_meteo_mcp/herramientas.py`, `src/integraciones/ejemplo_mcp_langgraph.py`, `tests/test_mcp_langchain.py`
- **funciones (13):** `_esquema_dict`, `_resolver_token_bearer`, `_anotacion`, `esquema_pydantic`, `_texto_resultado`, `ClienteMCP.__init__`, `ClienteMCP.inicializar`, `ClienteMCP.listar_herramientas`, `ClienteMCP.ejecutar`, `ClienteMCP.herramientas_langchain`, `ClienteMCP.conectar_stdio`, `ClienteMCP.conectar_http`, `ClienteMCP.conectar_meteosource`

## `src/integraciones/mcp_servidor_meteo.py`

- **importa:** `src/agente_meteorologia/__init__.py`, `src/agente_meteorologia/fuentes.py`, `src/agente_meteorologia/openmeteo.py`
- **importado por:** `tests/test_mcp_servidor_meteo.py`
- **funciones (6):** `_lugar`, `_sin_bloquear`, `buscar_lugar`, `pronostico_diario`, `clima_historico`, `main`

## `src/memoria/__init__.py`

- **importa:** —
- **importado por:** `src/agente_administrador/herramientas.py`, `src/api/app.py`, `src/canales/admin.py`, `src/canales/correo.py`, `src/canales/monitor.py`, `src/canales/web.py`, `tests/test_agente_administrador.py`, `tests/test_tarea2.py`, `tools/reset_evaluador.py`
- **funciones (0):** —

## `src/memoria/bd.py`

- **importa:** —
- **importado por:** `src/agente_administrador/herramientas.py`, `src/api/app.py`, `src/canales/admin.py`, `src/canales/correo.py`, `src/canales/monitor.py`, `src/canales/web.py`, `tests/test_agente_administrador.py`, `tests/test_tarea2.py`, `tools/reset_evaluador.py`
- **funciones (30):** `_ddl`, `_ahora`, `_mem`, `_pg_connect`, `_ensure_pg_ddl`, `_Db.__init__`, `_Db.execute`, `_conn`, `estado`, `guardar_mensaje`, `ultimo_agente`, `guardar_perfil`, `obtener_perfil`, `guardar_nombre`, `obtener_nombre`, `historial`, `historial_reciente`, `_norm`, `registrar_destinatario`, `baja_destinatario`, `listar_destinatarios`, `es_destinatario_permitido`, `correo_de_usuario`, `registrar_despacho`, `despachos` … (+5)

## `src/memoria/checkpointer.py`

- **importa:** —
- **importado por:** `src/agente_catering/graph.py`, `src/coordinador/graph.py`
- **funciones (1):** `crear_checkpointer`

## `src/observabilidad/__init__.py`

- **importa:** —
- **importado por:** `src/agente_catering/clima.py`, `src/agente_catering/graph.py`, `src/agente_meteorologia/fuentes.py`, `src/api/app.py`, `src/canales/admin.py`, `src/canales/correo.py`, `src/canales/monitor.py`, `src/rag/rag.py`, `tests/test_salud_externa.py`, `tests/test_traza.py`, `tests/test_visor_observabilidad.py`
- **funciones (0):** —

## `src/observabilidad/traza.py`

- **importa:** `src/config/__init__.py`, `src/config/almacen.py`
- **importado por:** `src/agente_catering/clima.py`, `src/agente_catering/graph.py`, `src/agente_meteorologia/fuentes.py`, `src/api/app.py`, `src/canales/admin.py`, `src/canales/correo.py`, `src/canales/monitor.py`, `src/rag/rag.py`, `tests/test_salud_externa.py`, `tests/test_traza.py`, `tests/test_visor_observabilidad.py`
- **funciones (18):** `_ahora`, `_siguiente`, `cerrar`, `registrar`, `_sin_secretos`, `registrar_auditoria`, `auditoria`, `registrar_externo`, `externo`, `salud_externa`, `llamadas_externas`, `cronometrar`, `envuelto`, `pasos_de`, `_percentil`, `lentitud`, `errores_recientes`, `podar`

## `src/rag/__init__.py`

- **importa:** `src/rag/rag.py`
- **importado por:** `src/agente_catering/graph.py`, `src/agente_catering/herramientas.py`, `tools/cargar_catering.py`
- **funciones (0):** —

## `src/rag/rag.py`

- **importa:** `src/config/__init__.py`, `src/config/ajustes.py`, `src/observabilidad/__init__.py`, `src/observabilidad/traza.py`
- **importado por:** `src/rag/__init__.py`, `tools/cargar_catering.py`
- **funciones (12):** `_config_store`, `_es_placeholder`, `_resolver_redis_url`, `_embeddings`, `_vector_store_redis`, `_borrar_indice_redis`, `_sin_encabezado`, `_leer_documentos`, `_fragmentos`, `cargar`, `buscar`, `disponible`

## `tests/__init__.py`

- **importa:** —
- **importado por:** —
- **funciones (0):** —

## `tests/conftest.py`

- **importa:** —
- **importado por:** —
- **funciones (0):** —

## `tests/test_admin_usuarios.py`

- **importa:** `src/canales/__init__.py`, `src/canales/admin.py`, `src/canales/sesion.py`
- **importado por:** —
- **funciones (48):** `TablaFalsa.__init__`, `TablaFalsa.listar`, `TablaFalsa.debe_cambiar`, `TablaFalsa.verificar`, `TablaFalsa.existe`, `TablaFalsa.admins`, `TablaFalsa.crear`, `TablaFalsa.cambiar_rol`, `TablaFalsa.eliminar`, `TablaFalsa.resetear_clave`, `servidor`, `_pedir`, `_NoSigue.redirect_request`, `_destino`, `_entrar`, `_accion`, `test_sin_sesion_manda_al_login`, `test_solo_admin_entra_a_la_administracion`, `test_la_clave_sale_de_la_tabla_no_del_entorno`, `test_un_post_sin_token_no_ejecuta_nada`, `test_crear_usuario_con_su_rol`, `test_no_se_pisa_la_clave_de_un_usuario_que_ya_existe`, `test_un_rol_inventado_se_rechaza`, `test_cambiar_rol_y_dar_de_baja`, `test_nadie_se_da_de_baja_a_si_mismo` … (+23)

## `tests/test_agente_administrador.py`

- **importa:** `src/agente_administrador/herramientas.py`, `src/memoria/__init__.py`, `src/memoria/bd.py`
- **importado por:** —
- **funciones (3):** `test_franja_por_hora`, `test_saludo_hora_estructura`, `test_perfil_nombre_idioma_saludo`

## `tests/test_ajustes_48a.py`

- **importa:** `src/coordinador/__init__.py`, `src/coordinador/a2a.py`, `src/coordinador/catalogo.py`, `src/coordinador/guardrails.py`
- **importado por:** —
- **funciones (21):** `_Resp.__init__`, `_Resp.raise_for_status`, `_Resp.json`, `_limpiar`, `test_texto_de_resultado_no_escapa_excepciones`, `test_texto_de_resultado_valido`, `test_texto_de_resultado_sin_texto_es_invalida`, `test_endpoint_clasico_interfaces_malformadas`, `test_dialecto_401_es_acceso_denegado`, `test_dialecto_403_es_acceso_denegado`, `test_dialecto_desconocido_no_se_clasifica_como_langgraph`, `test_dialecto_langgraph_por_error_assistant_id`, `test_recuperacion_id_identico_no_reintenta`, `post`, `test_recuperacion_busqueda_vacia_en_renovacion`, `test_ficha_cacheada_no_prueba_conectividad`, `test_disponibilidad_tres_estados`, `test_limpia_es_allow`, `test_secreto_es_sanitize`, `test_inyeccion_con_politica_block`, `test_malformada_es_block`

## `tests/test_arranque_servicios.py`

- **importa:** `src/canales/__init__.py`, `src/canales/admin.py`, `src/canales/monitor.py`
- **importado por:** —
- **funciones (6):** `ServidorFalso.__init__`, `ServidorFalso.serve_forever`, `limpiar`, `test_main_llega_a_servir`, `test_el_admin_avisa_si_la_tabla_no_tiene_ningun_admin`, `test_con_admins_no_avisa`

## `tests/test_bd_catalogo.py`

- **importa:** `src/catalogo/__init__.py`, `src/catalogo/bd_catalogo.py`
- **importado por:** —
- **funciones (17):** `ingrediente`, `receta`, `test_semilla_tiene_las_tres_cocinas`, `test_listar_recetas_filtra_por_cocina`, `test_resolver_nombre_sin_distinguir_mayusculas_ni_exacto`, `test_receta_inexistente_devuelve_nota`, `test_upsert_ingrediente_crea_y_actualiza`, `test_upsert_ingrediente_rechaza_datos_incompletos`, `test_borrar_ingrediente_en_uso_se_niega`, `test_borrar_ingrediente_libre_funciona`, `test_upsert_receta_crea_y_actualiza`, `test_upsert_receta_rechaza_datos_incompletos`, `test_set_item_y_costeo_reflejan_la_edicion`, `test_costeo_escala_por_personas`, `test_alergenos_se_derivan_de_los_ingredientes`, `test_borrar_item`, `test_borrar_receta_arrastra_sus_items`

## `tests/test_bd_recetas.py`

- **importa:** `src/agente_cocinachilena/__init__.py`, `src/agente_cocinachilena/bd_recetas.py`, `src/agente_cocinachilena/herramientas.py`
- **importado por:** —
- **funciones (9):** `test_hay_unas_20_recetas`, `test_ver_receta_trae_ingredientes_con_unidad`, `test_costeo_para_4_personas`, `test_escala_por_personas`, `test_receta_desconocida`, `test_clasificar_vegetariano`, `test_recetas_por_restriccion_vegana`, `test_info_nutricional_aprox`, `test_restriccion_desconocida`

## `tests/test_catering_grafo.py`

- **importa:** `src/agente_catering/__init__.py`, `src/agente_catering/aprobacion.py`, `src/agente_catering/clima.py`, `src/agente_catering/grafo.py`, `src/agente_catering/graph.py`, `src/agente_catering/registro.py`, `src/api/__init__.py`, `src/api/app.py`
- **importado por:** —
- **funciones (29):** `Fake.__init__`, `Fake.bind_tools`, `Fake._paso`, `Fake.with_structured_output`, `_tc`, `_grafo`, `_inv`, `_clima_json`, `test_e1_cotizar_react_a2a_c1`, `test_e11_consultar_es_otra_ruta`, `test_p2_tope_de_pasos`, `test_p3_herramienta_falla_dos_veces`, `test_e7_a2a_cae_replica_local_y_luego_c7`, `caido`, `test_modelos_caidos_ruta_determinista_sin_inventar`, `test_modelo_respaldo_se_usa_y_queda_registrado`, `test_pedir_dato_y_continuar_en_el_mismo_hilo`, `test_fuera_de_alcance_y_limites`, `test_inyeccion_bloqueada_antes_del_router`, `_cotizacion_base`, `test_e9c_descuento_50_bloqueado_sin_escribir`, `test_e9b_aprobacion_humana_cambia_resultado`, `test_e10b_correo_fuera_de_allowlist`, `test_modificar_agrega_personas`, `test_gateway_401_sin_clave_y_id_con_clave` … (+4)

## `tests/test_catering_reglas.py`

- **importa:** `src/agente_catering/__init__.py`, `src/agente_catering/extraccion.py`, `src/agente_catering/reglas.py`
- **importado por:** —
- **funciones (21):** `_c`, `test_limites_ok_con_pronostico`, `test_l1_l3_juntos_en_una_respuesta`, `test_l2_mismo_dia_y_mas_de_7_dias`, `test_mendoza_es_ar`, `test_bajo_techo_no_aplica`, `test_reglas_clima`, `test_c4_quita_crudo_y_c5_noche_fria`, `test_c7_sin_pronostico_no_inventa`, `test_logistica_carpa_obligatoria_y_opcional_no_suma`, `test_controlar_pedido`, `test_router_palabras_clave`, `test_extraer_evento_e1`, `test_extraer_pedido`, `test_personas_fuera_de_rango_llegan_a_l1`, `test_lugar_desconocido_se_bloquea_por_l3`, `test_la_conjuncion_no_se_pega_al_nombre_del_lugar`, `test_frases_con_en_no_son_lugares`, `test_pedido_nuevo_con_ordenes_incrustadas`, `test_fecha_en_lenguaje_natural`, `test_comuna_conocida_sigue_valiendo`

## `tests/test_config_almacen.py`

- **importa:** `src/config/__init__.py`, `src/config/ajustes.py`, `src/config/almacen.py`, `src/config/estado.py`, `src/config/usuarios.py`
- **importado por:** —
- **funciones (15):** `test_sin_pg_dsn_el_backend_es_el_fallback_inmem`, `test_conn_crea_su_ddl_y_traduce_placeholders`, `test_ajustes_guarda_y_lee_una_clave_permitida`, `test_ajustes_rechaza_clave_fuera_de_la_allowlist`, `test_ajustes_rechaza_valor_vacio`, `test_estados_no_expone_los_valores`, `test_estado_gemini_ida_y_vuelta`, `test_es_cuota_reconoce_el_error_de_cuota`, `test_crear_y_verificar_clave`, `test_la_clave_no_se_guarda_en_claro`, `test_cambio_obligatorio_al_primer_ingreso_y_su_quite`, `test_reset_por_admin_vuelve_a_exigir_cambio`, `test_clave_demasiado_corta_se_rechaza`, `test_rol_admin_se_distingue`, `test_seed_solo_siembra_si_la_tabla_esta_vacia`

## `tests/test_coordinador.py`

- **importa:** `src/coordinador/__init__.py`, `src/coordinador/a2a.py`, `src/coordinador/catalogo.py`, `src/coordinador/graph.py`
- **importado por:** —
- **funciones (9):** `test_parse_urls_agentes`, `test_catalogo_local_desde_env`, `test_catalogo_marca_locales_y_remotos`, `test_ficha_se_pide_una_vez_y_nombre_consistente`, `falsa_card`, `test_texto_de_resultado_recorre_artifacts`, `test_texto_de_resultado_no_duplica_ni_repite_la_pregunta`, `test_texto_de_resultado_sin_artifacts_usa_ultimo_mensaje_del_agente`, `test_grafo_supervisor_compila`

## `tests/test_descubre_mcp.py`

- **importa:** `scripts/descubre_mcp.py`
- **importado por:** —
- **funciones (3):** `test_formato_tabla_ordenada_y_argumentos`, `test_acepta_input_schema_del_sdk_mcp_23`, `test_extrae_place_id_de_search_places`

## `tests/test_eval_catering.py`

- **importa:** `src/agente_catering/__init__.py`, `src/agente_catering/evaluacion.py`
- **importado por:** —
- **funciones (2):** `test_conjunto_versionado_tiene_los_12_escenarios`, `test_eval_offline_todos_los_casos_pasan`

## `tests/test_guardrails.py`

- **importa:** `src/coordinador/__init__.py`, `src/coordinador/guardrails.py`
- **importado por:** —
- **funciones (14):** `test_entrada_vacia_se_bloquea`, `test_entrada_demasiado_larga_se_bloquea`, `test_entrada_normal_pasa`, `test_entrada_inyeccion_se_bloquea`, `test_entrada_inyeccion_leetspeak_e_ingles`, `test_entrada_con_digitos_normal_no_se_bloquea`, `test_redacta_google_api_key`, `test_redacta_password_y_token`, `test_texto_limpio_no_cambia`, `test_respuesta_remota_con_inyeccion_se_marca_como_dato`, `test_respuesta_remota_con_secreto_se_redacta`, `test_respuesta_remota_normal_queda_intacta`, `test_entrada_inyeccion_ofuscada_se_bloquea`, `test_entrada_legitima_con_acentos_y_numeros_no_se_bloquea`

## `tests/test_guardrails_auth_48.py`

- **importa:** `src/coordinador/__init__.py`, `src/coordinador/a2a.py`, `src/coordinador/auth.py`, `src/coordinador/guardrails.py`
- **importado por:** —
- **funciones (22):** `test_normalizar_quita_control_y_colapsa`, `test_entrada_tipo_invalido`, `test_entrada_educativa_sobre_seguridad_pasa`, `test_entrada_inyeccion_imperativa_se_bloquea`, `test_evaluar_remota_sanitiza_inyeccion`, `test_evaluar_remota_malformada_bloquea`, `test_evaluar_remota_politica_block`, `test_evaluar_remota_limpia`, `test_salida_coacciona_tipo`, `test_registrar_evento_no_lanza`, `test_encabezados_auth_con_y_sin_token`, `test_enmascarar_token_no_revela`, `test_autorizar_operacion_desconocida`, `test_autorizar_grafo_no_permitido`, `test_autorizar_operacion_no_permitida`, `test_autorizar_permitido`, `test_validar_token`, `test_cargar_identidades`, `test_cliente_adjunta_bearer`, `post`, `_R.raise_for_status`, `_R.json`

## `tests/test_interop_a2a.py`

- **importa:** `src/coordinador/__init__.py`, `src/coordinador/a2a.py`
- **importado por:** —
- **funciones (15):** `_Resp.__init__`, `_Resp.raise_for_status`, `_Resp.json`, `_limpiar`, `test_a_uuid_respeta_un_uuid`, `test_a_uuid_deriva_estable_de_texto`, `test_dialecto_clasico`, `test_dialecto_langgraph`, `test_agent_card_clasica`, `test_enviar_mensaje_clasico_postea_a_la_url_base`, `fake_post`, `test_card_clasica_reescribe_url`, `test_extraer_texto_y_ctx_coacciona_uuid`, `test_resultado_a2a_forma`, `test_puente_end_to_end`

## `tests/test_interop_sendmessage_51.py`

- **importa:** `src/coordinador/__init__.py`, `src/coordinador/a2a.py`
- **importado por:** —
- **funciones (12):** `_limpiar`, `_R.__init__`, `_R.raise_for_status`, `_R.json`, `test_textos_reconoce_type_y_text_minimo`, `test_desanidar_repr_de_lista`, `test_desanidar_texto_normal_no_cambia`, `test_fallback_a_sendmessage`, `post`, `test_sin_fallback_cuando_message_send_funciona`, `test_cache_metodo_evita_reintento`, `test_contextid_se_coacciona_a_uuid`

## `tests/test_mcp_langchain.py`

- **importa:** `src/integraciones/mcp_langchain.py`
- **importado por:** —
- **funciones (16):** `SesionFalsa.__init__`, `SesionFalsa.initialize`, `SesionFalsa.list_tools`, `SesionFalsa.call_tool`, `test_descubrimiento_y_conversion_a_structured_tool`, `test_ejecucion_de_herramienta_adaptada`, `test_error_de_herramienta_se_devuelve_como_texto`, `test_inicializacion_no_se_repite`, `ejercicio`, `test_conexion_stdio_cierra_transporte_y_sesion`, `TransporteFalso.__aenter__`, `TransporteFalso.__aexit__`, `SesionContextual.__aenter__`, `SesionContextual.__aexit__`, `test_token_bearer_directo_y_referenciado`, `test_version_oficial_mcp_compatible`

## `tests/test_mcp_servidor_meteo.py`

- **importa:** `src/integraciones/__init__.py`, `src/integraciones/mcp_servidor_meteo.py`
- **importado por:** —
- **funciones (16):** `sin_red`, `prohibido`, `caida`, `explota`, `llamar`, `test_publica_las_tres_herramientas_con_su_esquema`, `test_buscar_lugar_devuelve_coordenadas`, `test_buscar_lugar_ciudad_inexistente_devuelve_error_como_texto`, `test_el_geocoder_es_difuso_y_por_eso_se_devuelve_el_pais`, `test_pronostico_trae_lugar_y_dias`, `test_dias_se_acota_al_rango_de_open_meteo`, `test_si_open_meteo_se_cae_el_pronostico_sale_del_respaldo`, `test_con_las_dos_fuentes_caidas_informa_sin_lanzar`, `test_pronostico_de_ciudad_inexistente_no_consulta_la_fuente`, `test_historico_devuelve_lo_observado`, `test_historico_sin_dato_aun_lo_dice`

## `tests/test_meteo_mcp.py`

- **importa:** `src/agente_meteo_mcp/__init__.py`, `src/agente_meteo_mcp/graph.py`, `src/agente_meteo_mcp/herramientas.py`, `src/agente_meteo_mcp/prompts.py`, `src/agente_meteo_mcp/server.py`, `src/agente_meteorologia/__init__.py`, `src/agente_meteorologia/openmeteo.py`
- **importado por:** —
- **funciones (24):** `ClienteFalso.__init__`, `ClienteFalso.listar_herramientas`, `ClienteFalso.ejecutar`, `test_prompt_y_tarjeta`, `test_tools_mcp_se_descubren_antes_de_ejecutar`, `conexion`, `test_get_forecast_usa_place_id`, `test_get_forecast_solo_envia_place_id`, `test_get_weather_history_usa_place_id_y_fechas`, `test_respuesta_final_humana_sin_json_ni_campos_tecnicos`, `test_corta_signature_aunque_no_tenga_el_prefijo_extras`, `test_corta_extras_signature_con_espacios`, `test_separa_el_pronostico_por_dia`, `test_saltos_devuelve_el_mensaje_final_del_update`, `GrafoFalso.astream`, `test_guardia_clasifica_ejemplos_y_bloquea_sin_agente`, `ClasificadorFalso.ainvoke`, `ejercicio`, `test_diagrama_muestra_cada_tool_mcp`, `test_endpoint_http_devuelve_texto_limpio`, `responder_falso`, `test_pronostico_respaldo_usa_openmeteo`, `test_pronostico_respaldo_ciudad_no_ubicada`, `test_limpiar_respuesta_quita_extras_signature`

## `tests/test_metno_fuentes.py`

- **importa:** `src/agente_meteorologia/__init__.py`, `src/agente_meteorologia/fuentes.py`, `src/agente_meteorologia/metno.py`
- **importado por:** —
- **funciones (21):** `punto`, `fijar`, `test_simbolos_se_traducen_a_codigos_wmo`, `test_la_tormenta_gana_sobre_el_resto_del_simbolo`, `test_la_lluvia_no_se_cuenta_seis_veces`, `test_usa_el_bloque_de_6h_cuando_no_hay_de_1h`, `test_temperaturas_y_viento_del_dia`, `test_se_queda_con_la_condicion_mas_severa`, `test_un_dia_sin_temperaturas_se_omite_en_vez_de_inventarse`, `test_respeta_el_numero_de_dias_pedido`, `test_envia_el_user_agent_que_metno_exige`, `_R.__enter__`, `_R.__exit__`, `_R.read`, `_urlopen`, `test_con_open_meteo_sano_no_se_toca_el_respaldo`, `test_si_open_meteo_falla_responde_met_norway`, `_503`, `test_una_respuesta_vacia_tambien_dispara_el_respaldo`, `test_si_ambas_caen_propaga_el_error_de_la_primera`, `_timeout`

## `tests/test_monitor_csrf.py`

- **importa:** `src/canales/__init__.py`, `src/canales/monitor.py`, `src/canales/sesion.py`
- **importado por:** —
- **funciones (18):** `servidor`, `_pedir`, `_NoSigue.redirect_request`, `_entrar`, `test_sin_sesion_el_panel_manda_al_login`, `test_la_clave_sale_de_la_tabla_de_usuarios`, `test_un_vendedor_entra_pero_no_pasa_del_403`, `test_quitarle_el_rol_corta_el_acceso_sin_esperar_la_sesion`, `test_aprobar_ya_no_vive_en_el_monitor`, `test_el_panel_muestra_los_pendientes_pero_no_los_decide`, `test_salir_cierra_la_sesion`, `test_la_clave_inicial_compartida_no_abre_el_monitor`, `test_resetear_la_clave_corta_el_acceso_de_una_sesion_viva`, `test_un_lector_ve_el_monitor`, `test_el_panel_de_un_lector_no_trae_botones_de_aprobar`, `test_un_lector_si_puede_salir`, `test_el_monitor_ya_no_escribe_secretos`, `test_un_lector_tampoco_llega_a_config`

## `tests/test_resiliencia_a2a.py`

- **importa:** `src/coordinador/__init__.py`, `src/coordinador/a2a.py`, `src/coordinador/catalogo.py`, `src/coordinador/graph.py`
- **importado por:** —
- **funciones (17):** `_Resp.__init__`, `_Resp.raise_for_status`, `_Resp.json`, `_limpiar_caches`, `test_connect_error_es_agente_no_disponible`, `test_timeout_es_agente_no_disponible`, `test_http_500_es_agente_no_disponible`, `test_json_invalido_es_respuesta_invalida`, `test_grafo_desconocido_es_agente_no_disponible`, `test_catalogo_se_construye_con_un_agente_caido`, `card_falsa`, `test_consultar_devuelve_estado_controlado`, `FakeAgente.conocido`, `FakeAgente.preguntar`, `test_consultar_hace_fallback_local`, `FakeRemoto.conocido`, `FakeRemoto.preguntar`

## `tests/test_robustez_a2a_48.py`

- **importa:** `src/coordinador/__init__.py`, `src/coordinador/a2a.py`, `src/coordinador/catalogo.py`
- **importado por:** —
- **funciones (18):** `_Resp.__init__`, `_Resp.raise_for_status`, `_Resp.json`, `_limpiar`, `_agente`, `test_agente_disponible_muestra_descripcion`, `test_agente_desconectado_pero_conocido`, `test_agente_inexistente_no_elegible`, `test_recuperacion_tras_reconexion`, `card`, `test_no_confunde_indisponibilidad_con_ausencia_de_capacidad`, `test_assistant_id_estructura_invalida`, `test_assistant_id_no_es_lista`, `test_jsonrpc_error_es_error_protocolo`, `test_recuperacion_assistant_id_obsoleto`, `post`, `test_404_persistente_es_identificador_obsoleto`, `test_jerarquia_de_excepciones`

## `tests/test_salida_y_allowlist.py`

- **importa:** `src/coordinador/__init__.py`, `src/coordinador/catalogo.py`, `src/coordinador/graph.py`, `src/coordinador/guardrails.py`
- **importado por:** —
- **funciones (14):** `test_salida_redacta_google_key`, `test_salida_redacta_varios_secretos`, `test_salida_trunca_lo_excesivo`, `test_salida_vacia_da_marcador`, `test_salida_limpia_no_cambia`, `test_salida_cubre_mensaje_de_sin_agente`, `_env_limpio`, `test_sin_allowlist_permite_todos`, `test_allowlist_filtra_locales_y_remotos`, `test_allowlist_excluye_remoto_colado`, `test_allowlist_tolera_espacios_y_vacios`, `test_allowlist_vacia_equivale_a_sin_restriccion`, `test_guardia_salida_redacta_y_emite_mensaje`, `test_grafo_tiene_nodo_guardia_salida`

## `tests/test_salud_externa.py`

- **importa:** `src/agente_meteorologia/__init__.py`, `src/agente_meteorologia/fuentes.py`, `src/config/__init__.py`, `src/config/almacen.py`, `src/observabilidad/__init__.py`, `src/observabilidad/traza.py`
- **importado por:** —
- **funciones (13):** `limpio`, `test_el_error_se_anota_y_la_excepcion_sigue_su_camino`, `test_si_la_base_falla_no_se_lanza`, `test_una_respuesta_sin_datos_cuenta_como_error`, `test_la_caida_de_open_meteo_y_el_relevo_de_metno_quedan_los_dos`, `cae`, `test_con_el_primario_sano_no_se_anota_el_respaldo`, `test_salud_externa_resume_y_pone_lo_problematico_primero`, `test_el_ultimo_error_es_el_mas_reciente`, `test_llamadas_externas_se_puede_filtrar_por_servicio`, `test_la_llamada_queda_atada_a_la_ejecucion_en_curso`, `test_sin_contexto_la_llamada_se_guarda_igual`, `test_la_poda_alcanza_a_las_dos_tablas`

## `tests/test_seguridad_48b.py`

- **importa:** `src/coordinador/__init__.py`, `src/coordinador/a2a.py`, `src/coordinador/auth.py`
- **importado por:** —
- **funciones (14):** `_limpiar`, `test_token_no_se_envia_a_terceros`, `test_token_si_a_host_confiable`, `test_cliente_no_filtra_token_a_tercero`, `post`, `_R.raise_for_status`, `_R.json`, `_levantar_puente`, `_msg`, `test_puente_bloquea_inyeccion_en_entrada`, `test_puente_redacta_secreto_en_salida`, `test_puente_exige_token_si_configurado`, `test_puente_no_filtra_trazas`, `test_puente_card_publica_sin_token`

## `tests/test_tarea2.py`

- **importa:** `src/agente_administrador/__init__.py`, `src/agente_administrador/herramientas.py`, `src/agente_meteorologia/__init__.py`, `src/agente_meteorologia/bd_clima.py`, `src/agente_meteorologia/ciudades.py`, `src/agente_meteorologia/openmeteo.py`, `src/api/__init__.py`, `src/api/app.py`, `src/api/claves.py`, `src/canales/__init__.py`, `src/canales/correo.py`, `src/canales/grafo_imagen.py`, `src/canales/web.py`, `src/fichas.py`, `src/memoria/__init__.py`, `src/memoria/bd.py`
- **importado por:** —
- **funciones (12):** `test_api_key_clave_valida`, `test_memoria`, `test_ciudades`, `test_wmo_condicion`, `test_dia_semana_lo_calcula_la_herramienta`, `test_bd_clima`, `test_fichas_cuatro_agentes`, `test_administrador_tools`, `test_correo`, `test_consulta_rechaza_pregunta_vacia`, `test_web_cabeceras_seguridad`, `test_ultimo_agente_memoria_durable`

## `tests/test_texto_hablado.py`

- **importa:** `src/canales/web.py`
- **importado por:** —
- **funciones (7):** `correr`, `test_el_markdown_no_se_muestra_crudo`, `test_lo_que_se_muestra_conserva_el_id_y_el_signo_peso`, `test_no_se_dice_el_id_de_ejecucion`, `test_los_montos_se_dicen_en_pesos_no_en_dolares`, `test_el_separador_no_se_lee_como_punto_centrado`, `test_una_respuesta_vacia_no_rompe_nada`

## `tests/test_traza.py`

- **importa:** `src/agente_catering/__init__.py`, `src/agente_catering/graph.py`, `src/agente_catering/registro.py`, `src/config/__init__.py`, `src/config/almacen.py`, `src/observabilidad/__init__.py`, `src/observabilidad/traza.py`
- **importado por:** —
- **funciones (33):** `limpio`, `test_si_la_base_falla_no_se_lanza`, `explota`, `test_un_paso_sin_id_de_ejecucion_se_ignora`, `test_los_pasos_quedan_en_orden`, `test_dos_ejecuciones_llevan_ordenes_independientes`, `test_el_detalle_se_recorta_para_no_guardar_un_volcado`, `test_cronometrar_anota_el_paso_y_devuelve_lo_mismo`, `nodo`, `test_cronometrar_anota_el_error_y_LO_VUELVE_A_LANZAR`, `test_cronometrar_mide_de_verdad`, `test_cerrar_olvida_el_contador`, `test_percentil`, `test_lentitud_agrupa_por_paso_y_ordena_por_p95`, `test_errores_recientes_solo_trae_errores`, `test_una_ejecucion_abierta_queda_en_curso`, `test_cerrarla_completa_la_misma_fila_y_no_crea_otra`, `test_una_caida_queda_marcada_con_donde_se_corto`, `test_abrir_dos_veces_el_mismo_id_no_duplica_ni_pisa`, `test_en_curso_lista_las_que_nunca_cerraron`, `test_migrar_no_lanza_aunque_la_sentencia_sea_absurda`, `test_migrar_corre_una_sola_vez_por_proceso`, `ModeloFalso.__init__`, `ModeloFalso.bind_tools`, `ModeloFalso._paso` … (+8)

## `tests/test_usuarios_bootstrap.py`

- **importa:** `tools/usuarios_bootstrap.py`
- **importado por:** —
- **funciones (19):** `TablaFalsa.__init__`, `TablaFalsa.existe`, `TablaFalsa.listar`, `TablaFalsa.crear`, `TablaFalsa.asegurar`, `TablaFalsa.cambiar_rol`, `tabla`, `test_no_toca_la_clave_de_un_usuario_que_ya_existe`, `test_subir_a_admin_no_cambia_la_clave`, `test_es_idempotente`, `test_ninguna_accion_revela_una_clave`, `test_el_monitor_entra_como_admin_con_su_clave_actual`, `test_sin_variables_del_monitor_no_crea_nada_y_lo_dice`, `test_los_usuarios_de_prueba_nacen_con_cambio_obligatorio`, `test_a_quien_no_esta_en_la_tabla_no_lo_sube_y_avisa`, `test_simular_no_escribe`, `test_pone_lectores_sin_tocar_sus_claves`, `test_admin_y_lector_conviven_en_la_misma_corrida`, `test_poner_lectores_tambien_es_idempotente`

## `tests/test_visor_observabilidad.py`

- **importa:** `src/agente_catering/__init__.py`, `src/agente_catering/registro.py`, `src/canales/__init__.py`, `src/canales/monitor.py`, `src/canales/sesion.py`, `src/canales/vistas_traza.py`, `src/config/__init__.py`, `src/config/almacen.py`, `src/observabilidad/__init__.py`, `src/observabilidad/traza.py`
- **importado por:** —
- **funciones (18):** `limpio`, `servidor`, `_pedir`, `_NoSigue.redirect_request`, `_entrar`, `test_un_lector_ve_todas_las_vistas`, `test_sin_sesion_ninguna_vista_se_sirve`, `test_un_vendedor_no_ve_el_visor`, `test_la_traza_de_una_ejecucion_muestra_sus_pasos`, `test_una_ejecucion_que_no_existe_lo_dice_sin_reventar`, `test_una_ejecucion_vieja_sin_traza_lo_explica`, `test_el_filtro_de_estado_separa_las_que_fallaron`, `test_el_panel_avisa_de_las_ejecuciones_colgadas`, `test_la_auditoria_no_guarda_el_valor_de_un_secreto`, `test_todos_los_campos_sensibles_quedan_tapados`, `test_la_auditoria_registra_quien_y_sobre_que`, `test_la_poda_no_borra_la_auditoria`, `test_una_vista_no_puede_tumbar_el_monitor`

## `tools/aplicar_encabezados.py`

- **importa:** —
- **importado por:** `tools/evidencia_robustez.py`, `tools/guardar_evidencias.py`
- **funciones (23):** `exento`, `_git_creacion`, `_git_modificacion`, `_objetivo`, `_construir`, `_split_shebang`, `_tiene_encabezado_inicio`, `_quitar_encabezado_inicio`, `_creacion_previa`, `_header_hash_lines`, `_frontmatter`, `_strip_header_inner`, `_tiene_encabezado`, `fecha_al_dia`, `procesar`, `completar`, `linea`, `emitir`, `_notebooks`, `_del_repositorio`, `iter_archivos`, `_staged`, `main`

## `tools/cargar_catalogo_pg.py`

- **importa:** `src/catalogo/__init__.py`, `src/catalogo/datos.py`
- **importado por:** —
- **funciones (1):** `main`

## `tools/cargar_catering.py`

- **importa:** `src/__init__.py`, `src/agente_catering/__init__.py`, `src/agente_catering/grafo.py`, `src/rag/__init__.py`, `src/rag/rag.py`
- **importado por:** —
- **funciones (1):** `main`

## `tools/configurar_fichas.py`

- **importa:** `src/coordinador/__init__.py`, `src/coordinador/a2a.py`, `src/fichas.py`
- **importado por:** —
- **funciones (4):** `configurar`, `_nombre_actual`, `vigilar`, `main`

## `tools/coordinador_web.py`

- **importa:** `src/coordinador/__init__.py`, `src/coordinador/catalogo.py`, `src/coordinador/graph.py`
- **importado por:** —
- **funciones (16):** `_cargar`, `_resolver_ip`, `_detalle_destino`, `_preguntar`, `_agentes`, `_cargar_config`, `_aplicar_config`, `_guardar_config`, `_enviar_correo`, `Handler._ok`, `Handler._login`, `Handler._json`, `Handler.do_GET`, `Handler.do_POST`, `Handler.log_message`, `main`

## `tools/empaquetar_entrega.py`

- **importa:** —
- **importado por:** —
- **funciones (4):** `_git_ls_files`, `construir_carpeta_entrega`, `empaquetar`, `main`

## `tools/eval_catering.py`

- **importa:** `src/agente_catering/__init__.py`, `src/agente_catering/evaluacion.py`
- **importado por:** —
- **funciones (1):** `main`

## `tools/evidencia_local_catering.py`

- **importa:** `src/agente_catering/__init__.py`, `src/agente_catering/clima.py`, `src/agente_catering/graph.py`, `src/api/__init__.py`, `src/api/app.py`, `src/config/__init__.py`, `src/config/usuarios.py`
- **importado por:** —
- **funciones (9):** `a2a`, `Fake.__init__`, `Fake.bind_tools`, `Fake.with_structured_output`, `tc`, `show`, `Caido.bind_tools`, `Caido.with_structured_output`, `caido`

## `tools/evidencia_robustez.py`

- **importa:** `src/coordinador/__init__.py`, `src/coordinador/a2a.py`, `src/coordinador/catalogo.py`, `src/coordinador/graph.py`, `src/coordinador/guardrails.py`, `src/fichas.py`, `tools/aplicar_encabezados.py`
- **importado por:** —
- **funciones (6):** `_seccion_resiliencia`, `_seccion_forzado`, `_seccion_guardrails`, `_seccion_salida`, `_seccion_allowlist`, `main`

## `tools/exportar_pdf.py`

- **importa:** —
- **importado por:** —
- **funciones (1):** `exportar`

## `tools/generar_docs_rag.py`

- **importa:** `src/catalogo/__init__.py`, `src/catalogo/datos.py`
- **importado por:** —
- **funciones (3):** `_slug`, `_doc`, `main`

## `tools/guardar_evidencias.py`

- **importa:** `src/coordinador/catalogo.py`, `src/coordinador/graph.py`, `tools/aplicar_encabezados.py`
- **importado por:** —
- **funciones (5):** `_con_encabezado`, `_suf`, `guardar_catalogo`, `guardar_ronda`, `main`

## `tools/monitor_puente.py`

- **importa:** —
- **importado por:** —
- **funciones (23):** `_interpretar`, `_hora`, `FuenteLocal.__init__`, `FuenteLocal.descripcion`, `FuenteLocal.iniciar`, `FuenteLocal.nuevas_lineas`, `FuenteLocal.detener`, `FuenteRemota.__init__`, `FuenteRemota.descripcion`, `FuenteRemota.iniciar`, `FuenteRemota._leer`, `FuenteRemota.nuevas_lineas`, `FuenteRemota.detener`, `Monitor.__init__`, `Monitor._refrescar_origen`, `Monitor._reset_contadores`, `Monitor._cambiar_fuente`, `Monitor._cerrar`, `Monitor._auto_captura`, `Monitor._tic`, `Monitor._agregar`, `_construir_fuentes`, `main`

## `tools/monitor_web.py`

- **importa:** —
- **importado por:** —
- **funciones (9):** `_interpretar`, `_clase`, `_leer_eventos`, `_leer_baneos`, `Handler._autorizado`, `Handler._pedir_login`, `Handler.do_GET`, `Handler.log_message`, `main`

## `tools/probar_gemini.py`

- **importa:** —
- **importado por:** —
- **funciones (1):** `main`

## `tools/prueba_voz_correo.py`

- **importa:** —
- **importado por:** —
- **funciones (5):** `_SinRedireccion.redirect_request`, `_pedir`, `main`, `paso`, `_guardar`

## `tools/qa_adversa.py`

- **importa:** `tools/qa_entrega.py`
- **importado por:** —
- **funciones (1):** `main`

## `tools/qa_entrega.py`

- **importa:** —
- **importado por:** `tools/qa_adversa.py`, `tools/qa_mcp.py`
- **funciones (8):** `_SinRedir.redirect_request`, `_opener`, `_req`, `_chk`, `_consulta`, `_ejecucion`, `_resumen`, `run`

## `tools/qa_mcp.py`

- **importa:** `src/agente_meteorologia/__init__.py`, `src/agente_meteorologia/openmeteo.py`, `tools/qa_entrega.py`
- **importado por:** —
- **funciones (1):** `main`

## `tools/reset_evaluador.py`

- **importa:** `src/memoria/__init__.py`, `src/memoria/bd.py`
- **importado por:** —
- **funciones (5):** `_cargar_env`, `_ruta_memoria`, `_reset_sqlite`, `_reset_postgres`, `main`

## `tools/transcribir_video.py`

- **importa:** —
- **importado por:** —
- **funciones (5):** `_hhmmss`, `_extraer_wav`, `_muestras`, `transcribir`, `main`

## `tools/txt_a_png.py`

- **importa:** —
- **importado por:** —
- **funciones (4):** `_sin_encabezado`, `_fuente`, `render`, `main`

## `tools/usuarios_bootstrap.py`

- **importa:** `src/config/__init__.py`, `src/config/usuarios.py`
- **importado por:** `tests/test_usuarios_bootstrap.py`
- **funciones (4):** `_lista`, `aplicar`, `nota`, `main`