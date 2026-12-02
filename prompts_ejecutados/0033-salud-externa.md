<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0033-salud-externa.md`  
> **Objetivo:** Prompt de la fase 3: salud de los servicios externos, con historia.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Prompt 0033 — Salud de los servicios externos (fase 3 de 5)

Parte del pedido del PM del 2026-12-02: *"ver qué está lento, que se cae dentro, **que servicio
externo no funciona**, en què parte se pega"*. Aprobado como fase 3 de cinco.

**La pregunta que esto contesta** es la que uno se hace cada vez que algo va mal: *¿somos nosotros
o es el tercero?* Hasta ahora se respondía mirando logs a mano, y solo del momento: no había
historia.

El sistema depende de **siete** cosas que no controla —Gemini, Open-Meteo, MET Norway, el A2A del
especialista, dos servidores MCP, el SMTP y el Redis del RAG— y ya nos pasó con casi todas: la
clave de Meteosource rechazada, Open-Meteo con 503 durante horas, el Redis sin RediSearch, el buzón
que no existía.
