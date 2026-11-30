<!--encabezado-grupo-->
> **Archivo:** `evidencias/0018-protocolo-pr/EVIDENCIAS.md`  
> **Objetivo:** Evidencias 0018 — Protocolo de PR  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261130 1758 · **Última modificación:** 20261130 1759
<!--/encabezado-grupo-->

# Evidencias 0018 — Protocolo de PR

Prompt: [`prompts_ejecutados/0018-protocolo-pr.md`](../../prompts_ejecutados/0018-protocolo-pr.md) ·
Resultado: [`respuestas/0018-protocolo-pr.md`](../../respuestas/0018-protocolo-pr.md)

| # | Archivo | Qué prueba |
|---|---|---|
| 01 | [`01-mecanismo-encabezados.txt`](01-mecanismo-encabezados.txt) | El `--check --staged` falla cuando debe y pasa cuando debe, con el código de salida; la deuda histórica, por carpeta |

## Lo que el propio mecanismo encontró al estrenarlo

Tres cosas, y vale dejarlas anotadas porque son el argumento de por qué hacía falta:

1. **`docs/reglas/reglas_desarrollo.md` no tenía `Proyecto:`** — se escribió antes de que el
   encabezado tuviera 6 campos. El documento que define la regla no la cumplía.
2. **La plantilla de PR no encajaba**: su contenido pasa a ser el cuerpo de cada PR, así que un
   encabezado visible aparecería en todos. De ahí la exención explícita, con el encabezado en
   comentario HTML.
3. **Los `.md` de esta misma bitácora se escribieron con encabezado de almohadilla** en vez de la
   forma blockquote que corresponde a markdown. El `--check` los marcó y se corrigieron antes de
   commitear. Es exactamente el error que el mecanismo existe para atrapar.

## Qué NO se probó, y por qué

- **No se desplegó**: nada de este registro corre en la VPS (plantilla, reglas, hook y una guía).
- **No se reescribieron los archivos de la deuda histórica**: es una decisión, no un olvido. Ver
  §1 del resultado.
- **La fecha de `Última modificación` sigue sin sellarse**: el mecanismo verifica que el campo
  esté, no que diga la verdad. Sigue marcado 🚧 en §4.1.
