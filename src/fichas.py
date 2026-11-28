# --8<-- encabezado-grupo
# Archivo: src/fichas.py
# Objetivo: Fichas (Agent Card) de los agentes locales: nombre y descripcion (identidad funcional).
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261110 1952
# Última modificación: 20261128
# --8<-- fin-encabezado-grupo

"""Fichas (Agent Card) de los agentes locales: nombre y descripción.

Con A2A nativo de `langgraph dev`, la tarjeta la publica el servidor a partir del `name` y la
`description` del assistant. Aquí se definen esos textos y `tools/configurar_fichas.py` los aplica con
`PATCH /assistants/<id>`. Agentes LOCALES con identidad funcional (nombre = funcionalidad); el
`agente_administrador` conoce al resto a partir de estas fichas, y el supervisor del coordinador rutea
leyéndolas. Por eso cada descripción enumera, de forma clara y detallada, TODO lo que hace el agente
(y lo que NO hace), coherente con sus herramientas reales (`src/agente_<x>/herramientas.py`).
"""
from __future__ import annotations

FICHAS: dict[str, dict[str, str]] = {
    "agente_cocinachilena": {
        "name": "Agente de Cocina Chilena",
        "description": (
            "Especialista en COCINA CHILENA y su costeo (datos reales del catálogo). Qué hace: "
            "(1) LISTA las recetas chilenas disponibles (nombre, porciones base y descripción); "
            "(2) MUESTRA una receta con sus ingredientes, cantidad y unidad (acepta nombre parcial); "
            "(3) COSTEA una receta para N personas en CLP: costo por ingrediente "
            "(cantidad × precio unitario, escalado por N/porciones_base), costo total y costo por persona; "
            "(4) RECOMIENDA recetas según restricción —vegetariano, vegano, sin gluten o económica "
            "(costo por persona bajo un umbral)— devueltas ordenadas por costo; "
            "(5) da una ESTIMACIÓN NUTRICIONAL aproximada (kcal total y por persona). "
            "Las restricciones se derivan de los ingredientes (no es asesoría médica; las kcal son "
            "aproximadas). SOLO cocina chilena: no responde fuera de ese ámbito ni inventa precios "
            "(todo monto sale de las herramientas de costeo)."
        ),
    },
    "agente_meteorologia": {
        "name": "Agente de Meteorología",
        "description": (
            "Especialista en METEOROLOGÍA de CHILE, con una capacidad distintiva: la VERIFICACIÓN del "
            "pronóstico. Qué hace: (1) CLIMA DE HOY de una ciudad chilena —temperatura actual, mínima y "
            "máxima, condición y precipitación— con Open-Meteo (sin API key); (2) PRONÓSTICO de los "
            "próximos 7 días; (1) y (2) guardan un snapshot del día en el historial; (3) HISTORIAL: "
            "muestra lo que se pronosticó y quedó guardado para una fecha (YYYY-MM-DD); "
            "(4) COMPARA lo PRONOSTICADO con lo REALMENTE OBSERVADO (Open-Meteo archive) para una fecha "
            "pasada, con la diferencia de temperaturas (calidad del pronóstico). Horas en "
            "America/Santiago. Para el clima de cualquier ciudad del MUNDO o por hora, el agente es "
            "meteo_mcp. No responde fuera de la meteorología ni inventa datos."
        ),
    },
    "agente_administrador": {
        "name": "Agente Administrador",
        "description": (
            "Recepción y orientación de «Catering Sabores de Chile». Qué hace: (1) da la BIENVENIDA "
            "saludando según la hora de Santiago (buenos días / buenas tardes / buenas noches); "
            "(2) RECUERDA las preferencias del usuario —nombre, idioma y saludo— en memoria durable y las "
            "recupera en conversaciones futuras; (3) conoce las fichas de los demás agentes: LISTA qué "
            "agentes hay (con una línea de cada uno) y DESCRIBE uno en detalle cuando se lo piden; "
            "(4) ORIENTA sobre a qué agente conviene preguntar según la necesidad; (5) atiende saludos, "
            "cortesías y despedidas. NO resuelve la consulta especializada (cotizar, recetas, clima): "
            "orienta y deriva; no inventa capacidades que no estén en las fichas."
        ),
    },
    "meteo_mcp": {
        "name": "meteo_mcp",
        "description": (
            "Clima MUNDIAL en vivo mediante un servidor MCP de Meteosource. Qué hace: (1) BUSCA una "
            "ciudad o localidad del mundo y devuelve sus coincidencias y su place_id; (2) PRONÓSTICO por "
            "place_id (actual y próximos días, con detalle por hora); (3) HISTÓRICO meteorológico por "
            "place_id; (4) RESPALDO keyless con Open-Meteo (mundial) cuando el servidor MCP no está "
            "disponible, para no quedar sin respuesta. Es el agente de clima POR DEFECTO para cualquier "
            "país (incluido fuera de Chile, p. ej. Mendoza). No inventa datos ni responde temas ajenos a "
            "la meteorología."
        ),
    },
}
