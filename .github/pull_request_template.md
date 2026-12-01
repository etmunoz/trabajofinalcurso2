<!-- encabezado-grupo
Archivo: .github/pull_request_template.md
Objetivo: Plantilla del cuerpo de un PR; pone el DoD (reglas §13) delante de quien lo abre.
Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
Creación: 20261130
Última modificación: 20261130
fin-encabezado-grupo -->
<!-- El encabezado va como comentario HTML a propósito: este archivo se inyecta en el cuerpo
     de cada PR, y un encabezado visible aparecería en todos. Ver reglas §4.1 (alcance). -->

## Qué cambia y por qué

<!-- Dos o tres frases. El "por qué" importa más que el "qué": el diff ya dice el qué. -->

## Cómo se verifica

<!-- El comando y su resultado, no "ya funciona" (reglas §7). Ej.: env -u PG_DSN uv run pytest -q → N passed, 10 skipped. -->

```
uv run pytest -q  ->  
```

## ¿Toca zona sensible?

Marca lo que aplique; si marcas alguna, explica abajo qué cuidado tuviste (reglas §8.1 Paso 1).

- [ ] PostgreSQL o Redis **compartidos** de producción
- [ ] Secretos, `.env` o las plantillas `*.env.example`
- [ ] Gateway / `API_KEY` / autorización / roles
- [ ] Puertos o servicios `tfc2-*`, o `deploy/`
- [ ] Guardrails del coordinador o de los agentes
- [ ] Ninguna

## Definition of Done (reglas §13)

- [ ] Encabezado del archivo con **Última modificación** al día (§4.1)
- [ ] Docstrings **Objetivo / Entrada / Salida** en toda función no trivial (§4.2)
- [ ] Rutas y constantes nuevas desde el entorno o el almacén de config, no literales dispersos (§5)
- [ ] Variables de entorno nuevas en **`.env.example` y `deploy/tfc2.env.example`**, mismo commit (§5)
- [ ] Dependencias nuevas en **`pyproject.toml` y `requirements.txt`**, sin divergir (§2.1)
- [ ] Tests agregados o actualizados, y **`uv run pytest -q` en verde** (§6)
- [ ] La suite sigue corriendo **sin red ni PostgreSQL** (§6)
- [ ] Sin secretos ni datos reales en el repo; sin datos sensibles en logs (§5, §9)
- [ ] Persistencia **sin SQLite** para datos nuevos: PostgreSQL + InMem (§3.1)
- [ ] Respeta el **aislamiento**: puertos/servicios `tfc2-*`, PG/Redis compartidos con cuidado (§3.1, Anexo D)
- [ ] Todo en **español** (código, UI, mensajes, documentación)
- [ ] Commits con propósito único y mensaje **Conventional en español** (§8)
- [ ] Documentación afectada actualizada en el **mismo commit**: `docs/ARQUITECTURA.md`, `AGENTS.md`, y las reglas si cambió una (§10)
- [ ] Si una marca 🚧 dejó de aplicar porque el código existe **y se verificó**, se le quitó (§3)
- [ ] Si nació de un error que costó tiempo: hay **mecanismo** que lo detecta, no solo el arreglo (§11)

## Notas para quien revisa

<!-- Lo que sabes y el diff no muestra: qué NO probaste, qué quedó pendiente, qué decisión tomaste y por qué. -->

---
<sub>Lo mergea y despliega el PM (reglas §8). La recepción sigue el protocolo §8.1 y deja bitácora (§8.1 Paso 4).</sub>
