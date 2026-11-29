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
- **importado por:** —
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

- **importa:** `src/agente_meteorologia/__init__.py`, `src/agente_meteorologia/openmeteo.py`, `src/integraciones/mcp_langchain.py`
- **importado por:** `src/agente_meteo_mcp/graph.py`, `tests/test_meteo_mcp.py`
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
- **importado por:** `src/agente_meteo_mcp/herramientas.py`, `src/agente_meteorologia/herramientas.py`, `tests/test_meteo_mcp.py`, `tests/test_tarea2.py`
- **funciones (0):** —

## `src/agente_meteorologia/bd_clima.py`

- **importa:** —
- **importado por:** `src/agente_meteorologia/herramientas.py`, `tests/test_tarea2.py`
- **funciones (5):** `_conn`, `guardar_pronostico`, `guardar_observado`, `pronostico_guardado`, `observado_guardado`

## `src/agente_meteorologia/ciudades.py`

- **importa:** —
- **importado por:** `src/agente_meteorologia/herramientas.py`, `tests/test_tarea2.py`
- **funciones (3):** `normalizar`, `coords`, `listado`

## `src/agente_meteorologia/graph.py`

- **importa:** `src/agente_meteorologia/herramientas.py`, `src/agente_meteorologia/prompts.py`, `src/config/__init__.py`, `src/config/bootstrap.py`
- **importado por:** —
- **funciones (0):** —

## `src/agente_meteorologia/herramientas.py`

- **importa:** `src/agente_meteorologia/__init__.py`, `src/agente_meteorologia/bd_clima.py`, `src/agente_meteorologia/ciudades.py`, `src/agente_meteorologia/openmeteo.py`
- **importado por:** `src/agente_meteorologia/graph.py`
- **funciones (5):** `_hoy_santiago`, `pronostico_hoy`, `pronostico_semana`, `historial_pronostico`, `comparar_pronostico_vs_real`

## `src/agente_meteorologia/openmeteo.py`

- **importa:** —
- **importado por:** `src/agente_meteo_mcp/herramientas.py`, `src/agente_meteorologia/herramientas.py`, `tests/test_meteo_mcp.py`, `tests/test_tarea2.py`
- **funciones (6):** `dia_semana`, `condicion`, `_get`, `geocodificar`, `pronostico`, `observado`

## `src/agente_meteorologia/prompts.py`

- **importa:** —
- **importado por:** `src/agente_meteorologia/graph.py`
- **funciones (0):** —

## `src/api/__init__.py`

- **importa:** —
- **importado por:** `tests/test_tarea2.py`
- **funciones (0):** —

## `src/api/app.py`

- **importa:** `src/api/seguridad.py`, `src/canales/__init__.py`, `src/canales/correo.py`, `src/config/__init__.py`, `src/config/bootstrap.py`, `src/config/estado.py`, `src/coordinador/graph.py`, `src/fichas.py`, `src/memoria/__init__.py`, `src/memoria/bd.py`
- **importado por:** `tests/test_tarea2.py`
- **funciones (11):** `_log_acceso`, `_coordinador`, `salud`, `estado_clave`, `agentes`, `destinatarios`, `correo_estado`, `enviar`, `mi_correo`, `registrar_correo`, `consulta`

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
- **importado por:** `src/api/app.py`, `src/canales/correo.py`, `tests/test_tarea2.py`
- **funciones (0):** —

## `src/canales/admin.py`

- **importa:** `src/catalogo/__init__.py`, `src/catalogo/bd_catalogo.py`, `src/catalogo/datos.py`, `src/config/__init__.py`, `src/config/ajustes.py`, `src/config/usuarios.py`, `src/memoria/__init__.py`, `src/memoria/bd.py`
- **importado por:** —
- **funciones (20):** `_es_secreto`, `_mask`, `_pagina`, `_vista_inicio`, `_vista_destinatarios`, `_vista_usuarios`, `_vista_config`, `_vista_perfiles`, `_vista_perfil`, `_vista_catalogo`, `_vista_receta`, `Handler._auth_ok`, `Handler._pide_auth`, `Handler._responder`, `Handler._redirect`, `Handler._form`, `Handler.do_GET`, `Handler.do_POST`, `Handler.log_message`, `main`

## `src/canales/correo.py`

- **importa:** `src/canales/__init__.py`, `src/canales/grafo_imagen.py`, `src/memoria/__init__.py`, `src/memoria/bd.py`
- **importado por:** `src/api/app.py`, `tests/test_tarea2.py`
- **funciones (3):** `_ruta_txt`, `componer`, `enviar`

## `src/canales/grafo_imagen.py`

- **importa:** —
- **importado por:** `src/canales/correo.py`, `tests/test_tarea2.py`
- **funciones (2):** `mermaid_coordinador`, `png_coordinador`

## `src/canales/monitor.py`

- **importa:** `src/config/__init__.py`, `src/config/ajustes.py`, `src/config/estado.py`, `src/memoria/__init__.py`, `src/memoria/bd.py`
- **importado por:** —
- **funciones (12):** `_banner_gemini`, `_tabla`, `_pagina_panel`, `_pagina_config`, `badge`, `Handler._auth_ok`, `Handler._login`, `Handler._html`, `Handler.do_GET`, `Handler.do_POST`, `Handler.log_message`, `main`

## `src/canales/web.py`

- **importa:** `src/config/__init__.py`, `src/config/usuarios.py`, `src/memoria/__init__.py`, `src/memoria/bd.py`
- **importado por:** `tests/test_tarea2.py`
- **funciones (21):** `_parse_usuarios`, `_proxy`, `_throttled`, `_fallo`, `_ok_login`, `_nueva_sesion`, `_usuario_sesion`, `_pagina_login`, `_pagina_cambiar`, `_pagina_admin`, `Handler.end_headers`, `Handler._html`, `Handler._json`, `Handler._redirect`, `Handler._ruta`, `Handler._form`, `Handler._cuerpo`, `Handler.do_GET`, `Handler.do_POST`, `Handler.log_message`, `main`

## `src/catalogo/__init__.py`

- **importa:** —
- **importado por:** `src/agente_cocinachilena/bd_recetas.py`, `src/canales/admin.py`, `src/catalogo/bd_catalogo.py`, `tests/test_bd_catalogo.py`, `tools/cargar_catalogo_pg.py`, `tools/generar_docs_rag.py`
- **funciones (0):** —

## `src/catalogo/bd_catalogo.py`

- **importa:** `src/catalogo/__init__.py`, `src/catalogo/datos.py`, `src/config/__init__.py`, `src/config/almacen.py`
- **importado por:** `src/agente_cocinachilena/bd_recetas.py`, `src/canales/admin.py`, `tests/test_bd_catalogo.py`
- **funciones (15):** `_sembrar`, `_asegurar`, `_resolver`, `listar_ingredientes`, `listar_recetas`, `ver_receta`, `alergenos_de`, `costear_receta`, `resumen`, `upsert_ingrediente`, `borrar_ingrediente`, `upsert_receta`, `set_item`, `borrar_item`, `borrar_receta`

## `src/catalogo/datos.py`

- **importa:** —
- **importado por:** `src/canales/admin.py`, `src/catalogo/bd_catalogo.py`, `tools/cargar_catalogo_pg.py`, `tools/generar_docs_rag.py`
- **funciones (3):** `alergenos_de`, `recetas_por_cocina`, `resumen`

## `src/config/__init__.py`

- **importa:** —
- **importado por:** `src/agente_administrador/graph.py`, `src/agente_cocinachilena/graph.py`, `src/agente_meteorologia/graph.py`, `src/api/app.py`, `src/canales/admin.py`, `src/canales/monitor.py`, `src/canales/web.py`, `src/catalogo/bd_catalogo.py`, `src/config/ajustes.py`, `src/config/bootstrap.py`, `src/config/estado.py`, `src/config/usuarios.py`, `src/coordinador/graph.py`, `src/rag/rag.py`, `tests/test_config_almacen.py`
- **funciones (0):** —

## `src/config/ajustes.py`

- **importa:** `src/config/__init__.py`, `src/config/almacen.py`
- **importado por:** `src/canales/admin.py`, `src/canales/monitor.py`, `src/config/bootstrap.py`, `src/rag/rag.py`, `tests/test_config_almacen.py`
- **funciones (5):** `_ahora`, `set`, `get`, `todos`, `estados`

## `src/config/almacen.py`

- **importa:** —
- **importado por:** `src/catalogo/bd_catalogo.py`, `src/config/ajustes.py`, `src/config/estado.py`, `src/config/usuarios.py`, `tests/test_config_almacen.py`
- **funciones (6):** `_mem`, `_pg_connect`, `_Db.__init__`, `_Db.execute`, `conn`, `backend`

## `src/config/bootstrap.py`

- **importa:** `src/config/__init__.py`, `src/config/ajustes.py`
- **importado por:** `src/agente_administrador/graph.py`, `src/agente_cocinachilena/graph.py`, `src/agente_meteorologia/graph.py`, `src/api/app.py`, `src/coordinador/graph.py`
- **funciones (0):** —

## `src/config/estado.py`

- **importa:** `src/config/__init__.py`, `src/config/almacen.py`
- **importado por:** `src/api/app.py`, `src/canales/monitor.py`, `tests/test_config_almacen.py`
- **funciones (3):** `es_cuota`, `set_gemini`, `gemini`

## `src/config/usuarios.py`

- **importa:** `src/config/__init__.py`, `src/config/almacen.py`
- **importado por:** `src/canales/admin.py`, `src/canales/web.py`, `tests/test_config_almacen.py`
- **funciones (11):** `_ahora`, `_hash`, `crear`, `hay_usuarios`, `seed`, `verificar`, `debe_cambiar`, `es_admin`, `cambiar_clave`, `resetear_clave`, `listar`

## `src/coordinador/__init__.py`

- **importa:** —
- **importado por:** `src/coordinador/a2a.py`, `src/coordinador/catalogo.py`, `src/coordinador/graph.py`, `tests/test_ajustes_48a.py`, `tests/test_coordinador.py`, `tests/test_guardrails.py`, `tests/test_guardrails_auth_48.py`, `tests/test_interop_a2a.py`, `tests/test_interop_sendmessage_51.py`, `tests/test_resiliencia_a2a.py`, `tests/test_robustez_a2a_48.py`, `tests/test_salida_y_allowlist.py`, `tests/test_seguridad_48b.py`, `tools/configurar_fichas.py`, `tools/coordinador_web.py`, `tools/evidencia_robustez.py`
- **funciones (0):** —

## `src/coordinador/a2a.py`

- **importa:** `src/coordinador/__init__.py`, `src/coordinador/auth.py`
- **importado por:** `src/coordinador/catalogo.py`, `src/coordinador/graph.py`, `tests/test_ajustes_48a.py`, `tests/test_coordinador.py`, `tests/test_guardrails_auth_48.py`, `tests/test_interop_a2a.py`, `tests/test_interop_sendmessage_51.py`, `tests/test_resiliencia_a2a.py`, `tests/test_robustez_a2a_48.py`, `tests/test_seguridad_48b.py`, `tools/configurar_fichas.py`, `tools/evidencia_robustez.py`
- **funciones (24):** `_timeout`, `ErrorA2A.__init__`, `_motivo`, `_pedir`, `_json`, `dialecto`, `_card_clasica`, `_host_privado`, `_endpoint_clasico`, `_cuerpo_message_send`, `_cuerpo_sendmessage`, `_codigo_error`, `_desanidar`, `assistant_id`, `invalidar_assistant_id`, `agent_card`, `nuevo_context_id`, `a_uuid`, `_textos`, `_texto_de_resultado`, `_d`, `enviar_mensaje`, `_post_clasico`, `_una_vez`

## `src/coordinador/auth.py`

- **importa:** —
- **importado por:** `src/coordinador/a2a.py`, `src/coordinador/graph.py`, `tests/test_guardrails_auth_48.py`, `tests/test_seguridad_48b.py`
- **funciones (10):** `_hosts_confiables`, `token_para`, `token_cliente`, `enmascarar_token`, `encabezados_auth`, `_conjunto`, `autorizar`, `validar_token`, `cargar_identidades`, `modo_demo`

## `src/coordinador/catalogo.py`

- **importa:** `src/coordinador/__init__.py`, `src/coordinador/a2a.py`, `src/fichas.py`
- **importado por:** `src/coordinador/graph.py`, `tests/test_ajustes_48a.py`, `tests/test_coordinador.py`, `tests/test_resiliencia_a2a.py`, `tests/test_robustez_a2a_48.py`, `tests/test_salida_y_allowlist.py`, `tools/coordinador_web.py`, `tools/evidencia_robustez.py`, `tools/guardar_evidencias.py`
- **funciones (15):** `AgenteRemoto._clave`, `AgenteRemoto.card`, `AgenteRemoto.card_conocida`, `AgenteRemoto.estado`, `AgenteRemoto.disponibilidad`, `AgenteRemoto.disponible`, `AgenteRemoto.conocido`, `AgenteRemoto._ficha_local`, `AgenteRemoto.nombre`, `AgenteRemoto.descripcion`, `AgenteRemoto.preguntar`, `_parse_urls_agentes`, `_agentes_permitidos`, `construir_catalogo`, `texto_catalogo`

## `src/coordinador/graph.py`

- **importa:** `src/config/__init__.py`, `src/config/bootstrap.py`, `src/coordinador/__init__.py`, `src/coordinador/a2a.py`, `src/coordinador/auth.py`, `src/coordinador/catalogo.py`, `src/coordinador/guardrails.py`, `src/coordinador/prompts.py`
- **importado por:** `src/api/app.py`, `tests/test_coordinador.py`, `tests/test_resiliencia_a2a.py`, `tests/test_salida_y_allowlist.py`, `tools/coordinador_web.py`, `tools/evidencia_robustez.py`, `tools/guardar_evidencias.py`
- **funciones (14):** `_responder_local`, `_ultimo_texto`, `_historial_breve`, `guardia_entrada`, `_normalizar_elegido`, `_agente_previo`, `enrutar`, `consultar`, `sin_agente`, `guardia_salida`, `_rama_entrada`, `_rama`, `_checkpointer`, `_construir_grafo`

## `src/coordinador/guardrails.py`

- **importa:** —
- **importado por:** `src/coordinador/graph.py`, `tests/test_ajustes_48a.py`, `tests/test_guardrails.py`, `tests/test_guardrails_auth_48.py`, `tests/test_salida_y_allowlist.py`, `tools/evidencia_robustez.py`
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
- **importado por:** —
- **funciones (0):** —

## `src/integraciones/ejemplo_mcp_langgraph.py`

- **importa:** `src/integraciones/mcp_langchain.py`
- **importado por:** —
- **funciones (2):** `herramientas_meteosource`, `consultar_meteosource`

## `src/integraciones/mcp_langchain.py`

- **importa:** —
- **importado por:** `scripts/descubre_mcp.py`, `src/agente_meteo_mcp/herramientas.py`, `src/integraciones/ejemplo_mcp_langgraph.py`, `tests/test_mcp_langchain.py`
- **funciones (13):** `_esquema_dict`, `_resolver_token_bearer`, `_anotacion`, `esquema_pydantic`, `_texto_resultado`, `ClienteMCP.__init__`, `ClienteMCP.inicializar`, `ClienteMCP.listar_herramientas`, `ClienteMCP.ejecutar`, `ClienteMCP.herramientas_langchain`, `ClienteMCP.conectar_stdio`, `ClienteMCP.conectar_http`, `ClienteMCP.conectar_meteosource`

## `src/memoria/__init__.py`

- **importa:** —
- **importado por:** `src/agente_administrador/herramientas.py`, `src/api/app.py`, `src/canales/admin.py`, `src/canales/correo.py`, `src/canales/monitor.py`, `src/canales/web.py`, `tests/test_agente_administrador.py`, `tests/test_tarea2.py`, `tools/reset_evaluador.py`
- **funciones (0):** —

## `src/memoria/bd.py`

- **importa:** —
- **importado por:** `src/agente_administrador/herramientas.py`, `src/api/app.py`, `src/canales/admin.py`, `src/canales/correo.py`, `src/canales/monitor.py`, `src/canales/web.py`, `tests/test_agente_administrador.py`, `tests/test_tarea2.py`, `tools/reset_evaluador.py`
- **funciones (30):** `_ddl`, `_ahora`, `_mem`, `_pg_connect`, `_ensure_pg_ddl`, `_Db.__init__`, `_Db.execute`, `_conn`, `estado`, `guardar_mensaje`, `ultimo_agente`, `guardar_perfil`, `obtener_perfil`, `guardar_nombre`, `obtener_nombre`, `historial`, `historial_reciente`, `_norm`, `registrar_destinatario`, `baja_destinatario`, `listar_destinatarios`, `es_destinatario_permitido`, `correo_de_usuario`, `registrar_despacho`, `despachos` … (+5)

## `src/rag/__init__.py`

- **importa:** `src/rag/rag.py`
- **importado por:** —
- **funciones (0):** —

## `src/rag/rag.py`

- **importa:** `src/config/__init__.py`, `src/config/ajustes.py`
- **importado por:** `src/rag/__init__.py`
- **funciones (12):** `_config_store`, `_es_placeholder`, `_resolver_redis_url`, `_embeddings`, `_vector_store_redis`, `_borrar_indice_redis`, `_sin_encabezado`, `_leer_documentos`, `_fragmentos`, `cargar`, `buscar`, `disponible`

## `tests/__init__.py`

- **importa:** —
- **importado por:** —
- **funciones (0):** —

## `tests/conftest.py`

- **importa:** —
- **importado por:** —
- **funciones (0):** —

## `tests/test_agente_administrador.py`

- **importa:** `src/agente_administrador/herramientas.py`, `src/memoria/__init__.py`, `src/memoria/bd.py`
- **importado por:** —
- **funciones (3):** `test_franja_por_hora`, `test_saludo_hora_estructura`, `test_perfil_nombre_idioma_saludo`

## `tests/test_ajustes_48a.py`

- **importa:** `src/coordinador/__init__.py`, `src/coordinador/a2a.py`, `src/coordinador/catalogo.py`, `src/coordinador/guardrails.py`
- **importado por:** —
- **funciones (21):** `_Resp.__init__`, `_Resp.raise_for_status`, `_Resp.json`, `_limpiar`, `test_texto_de_resultado_no_escapa_excepciones`, `test_texto_de_resultado_valido`, `test_texto_de_resultado_sin_texto_es_invalida`, `test_endpoint_clasico_interfaces_malformadas`, `test_dialecto_401_es_acceso_denegado`, `test_dialecto_403_es_acceso_denegado`, `test_dialecto_desconocido_no_se_clasifica_como_langgraph`, `test_dialecto_langgraph_por_error_assistant_id`, `test_recuperacion_id_identico_no_reintenta`, `post`, `test_recuperacion_busqueda_vacia_en_renovacion`, `test_ficha_cacheada_no_prueba_conectividad`, `test_disponibilidad_tres_estados`, `test_limpia_es_allow`, `test_secreto_es_sanitize`, `test_inyeccion_con_politica_block`, `test_malformada_es_block`

## `tests/test_bd_catalogo.py`

- **importa:** `src/catalogo/__init__.py`, `src/catalogo/bd_catalogo.py`
- **importado por:** —
- **funciones (17):** `ingrediente`, `receta`, `test_semilla_tiene_las_tres_cocinas`, `test_listar_recetas_filtra_por_cocina`, `test_resolver_nombre_sin_distinguir_mayusculas_ni_exacto`, `test_receta_inexistente_devuelve_nota`, `test_upsert_ingrediente_crea_y_actualiza`, `test_upsert_ingrediente_rechaza_datos_incompletos`, `test_borrar_ingrediente_en_uso_se_niega`, `test_borrar_ingrediente_libre_funciona`, `test_upsert_receta_crea_y_actualiza`, `test_upsert_receta_rechaza_datos_incompletos`, `test_set_item_y_costeo_reflejan_la_edicion`, `test_costeo_escala_por_personas`, `test_alergenos_se_derivan_de_los_ingredientes`, `test_borrar_item`, `test_borrar_receta_arrastra_sus_items`

## `tests/test_bd_recetas.py`

- **importa:** `src/agente_cocinachilena/__init__.py`, `src/agente_cocinachilena/bd_recetas.py`, `src/agente_cocinachilena/herramientas.py`
- **importado por:** —
- **funciones (9):** `test_hay_unas_20_recetas`, `test_ver_receta_trae_ingredientes_con_unidad`, `test_costeo_para_4_personas`, `test_escala_por_personas`, `test_receta_desconocida`, `test_clasificar_vegetariano`, `test_recetas_por_restriccion_vegana`, `test_info_nutricional_aprox`, `test_restriccion_desconocida`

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

## `tests/test_meteo_mcp.py`

- **importa:** `src/agente_meteo_mcp/__init__.py`, `src/agente_meteo_mcp/graph.py`, `src/agente_meteo_mcp/herramientas.py`, `src/agente_meteo_mcp/prompts.py`, `src/agente_meteo_mcp/server.py`, `src/agente_meteorologia/__init__.py`, `src/agente_meteorologia/openmeteo.py`
- **importado por:** —
- **funciones (24):** `ClienteFalso.__init__`, `ClienteFalso.listar_herramientas`, `ClienteFalso.ejecutar`, `test_prompt_y_tarjeta`, `test_tools_mcp_se_descubren_antes_de_ejecutar`, `conexion`, `test_get_forecast_usa_place_id`, `test_get_forecast_solo_envia_place_id`, `test_get_weather_history_usa_place_id_y_fechas`, `test_respuesta_final_humana_sin_json_ni_campos_tecnicos`, `test_corta_signature_aunque_no_tenga_el_prefijo_extras`, `test_corta_extras_signature_con_espacios`, `test_separa_el_pronostico_por_dia`, `test_saltos_devuelve_el_mensaje_final_del_update`, `GrafoFalso.astream`, `test_guardia_clasifica_ejemplos_y_bloquea_sin_agente`, `ClasificadorFalso.ainvoke`, `ejercicio`, `test_diagrama_muestra_cada_tool_mcp`, `test_endpoint_http_devuelve_texto_limpio`, `responder_falso`, `test_pronostico_respaldo_usa_openmeteo`, `test_pronostico_respaldo_ciudad_no_ubicada`, `test_limpiar_respuesta_quita_extras_signature`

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

## `tests/test_seguridad_48b.py`

- **importa:** `src/coordinador/__init__.py`, `src/coordinador/a2a.py`, `src/coordinador/auth.py`
- **importado por:** —
- **funciones (14):** `_limpiar`, `test_token_no_se_envia_a_terceros`, `test_token_si_a_host_confiable`, `test_cliente_no_filtra_token_a_tercero`, `post`, `_R.raise_for_status`, `_R.json`, `_levantar_puente`, `_msg`, `test_puente_bloquea_inyeccion_en_entrada`, `test_puente_redacta_secreto_en_salida`, `test_puente_exige_token_si_configurado`, `test_puente_no_filtra_trazas`, `test_puente_card_publica_sin_token`

## `tests/test_tarea2.py`

- **importa:** `src/agente_administrador/__init__.py`, `src/agente_administrador/herramientas.py`, `src/agente_meteorologia/__init__.py`, `src/agente_meteorologia/bd_clima.py`, `src/agente_meteorologia/ciudades.py`, `src/agente_meteorologia/openmeteo.py`, `src/api/__init__.py`, `src/api/app.py`, `src/api/claves.py`, `src/canales/__init__.py`, `src/canales/correo.py`, `src/canales/grafo_imagen.py`, `src/canales/web.py`, `src/fichas.py`, `src/memoria/__init__.py`, `src/memoria/bd.py`
- **importado por:** —
- **funciones (12):** `test_api_key_clave_valida`, `test_memoria`, `test_ciudades`, `test_wmo_condicion`, `test_dia_semana_lo_calcula_la_herramienta`, `test_bd_clima`, `test_fichas_cuatro_agentes`, `test_administrador_tools`, `test_correo`, `test_consulta_rechaza_pregunta_vacia`, `test_web_cabeceras_seguridad`, `test_ultimo_agente_memoria_durable`

## `tools/aplicar_encabezados.py`

- **importa:** —
- **importado por:** `tools/evidencia_robustez.py`, `tools/guardar_evidencias.py`
- **funciones (15):** `_git_creacion`, `_objetivo`, `_construir`, `_split_shebang`, `_tiene_encabezado_inicio`, `_quitar_encabezado_inicio`, `_creacion_previa`, `_header_hash_lines`, `_frontmatter`, `_strip_header_inner`, `_tiene_encabezado`, `procesar`, `_notebooks`, `iter_archivos`, `main`

## `tools/cargar_catalogo_pg.py`

- **importa:** `src/catalogo/__init__.py`, `src/catalogo/datos.py`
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

## `tools/qa_entrega.py`

- **importa:** —
- **importado por:** —
- **funciones (8):** `NoRedir.redirect_request`, `opener`, `req`, `chk`, `login`, `consulta`, `run`, `uno`

## `tools/reset_evaluador.py`

- **importa:** `src/memoria/__init__.py`, `src/memoria/bd.py`
- **importado por:** —
- **funciones (5):** `_cargar_env`, `_ruta_memoria`, `_reset_sqlite`, `_reset_postgres`, `main`

## `tools/txt_a_png.py`

- **importa:** —
- **importado por:** —
- **funciones (4):** `_sin_encabezado`, `_fuente`, `render`, `main`