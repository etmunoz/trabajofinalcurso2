<!--encabezado-grupo-->
> **Archivo:** `respuestas/0012-ingenieria-indice-estructura-auditoria.md`
> **Objetivo:** Registro 0012 — resultado: índice, estructura y auditoría ligera.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 2234 · **Última modificación:** 20261128 2234
<!--/encabezado-grupo-->

# Registro 0012 · Resultado — Índice, estructura y auditoría

**Fecha:** 2026-11-28.

## 1. Entregables

- **Índice único (paso 5):** sección "Documentación — dónde está cada cosa" en `README.md` — tabla que
  mapea "si buscas X → este documento" (constitución, especificación, reglas, PROPUESTA/pauta, plan,
  arquitectura, despliegue, entorno local, manuales, históricos, bitácora).
- **Estructura (paso 4, ligero):** `docs/historicos/README.md` (convención de archivo) y
  `docs/manuales/README.md` (lugar fijo + mapa de los 8 del núcleo, se crean solo los que aportan).
- **Auditoría (paso 7):** `docs/referencias/auditoria-codigo-muerto.md`.

## 2. Resultado de la auditoría ligera

- **Código muerto confirmado (A):** `tools/coordinador_web.py`, `tools/evidencia_robustez.py`,
  `tools/empaquetar_entrega.py` — sin consumidor y acoplados a agentes **podados** (T2).
- **Revisar (B):** `tools/monitor_web.py`, `tools/monitor_puente.py` (default a un agente podado).
- **Nit (C):** ejemplo viejo en el docstring de `tools/configurar_fichas.py`.
- **Referencias cruzadas** a actualizar al retirar A: `PLAN.md`, `docs/MEJORAS_FUTURAS.md`,
  `docs/adopcion_ingenieria.md`.
- **Decisión:** el estándar dice *auditar no es reparar* → **no se borró nada**. El retiro de A va en un
  **PR aparte, con confirmación del PM**. No es urgente (no bloquea `agente_catering`).

## 3. Adopción actualizada

`docs/adopcion_ingenieria.md`: paso 4 `~` (ligero), paso 5 `✅`, paso 6 `~` (carpeta + mapa), paso 7 `✅`.
Quedan 8 (seguridad, con `agente_catering`) y 9 (cierre, al final).
