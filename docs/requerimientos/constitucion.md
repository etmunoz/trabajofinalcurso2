<!--encabezado-grupo-->
> **Archivo:** `docs/requerimientos/constitucion.md`
> **Objetivo:** Principios que mandan sobre el resto de la documentación del proyecto.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 1804 · **Última modificación:** 20261128 1804
<!--/encabezado-grupo-->

# Constitución — Trabajo Final Curso 2 ("Catering Sabores de Chile")

**Autor:** el PM (Ezequiel Muñoz). **Fecha:** 2026-11-28.

Esto es lo que no se negocia. Cuando una regla de desarrollo, un manual o un plan
contradiga un principio de acá, **manda el principio**. Es un proyecto académico:
pocos principios, claros, y cada uno dice **cuándo se rompe** y **cómo se nota**.

## P1 · Todo en español

Todo lo que una persona lee para usar o evaluar el sistema va en español: la interfaz
de los tres sitios, los mensajes de los agentes, los errores que ve el usuario y la
documentación. El código y los nombres técnicos pueden quedar en su idioma natural.

- **Se rompe cuando** aparece texto de cara al usuario (UI, respuesta de un agente,
  error visible, documento) en otro idioma.
- **Se nota** cuando el docente o un compañero se topa con texto en inglés al operar
  el sistema o al leer la documentación.

## P2 · Simplicidad sobre sofisticación; la pauta manda

Es una tarea de universidad. No se agrega complejidad que la pauta funcional no pida.
Ante dos caminos, se elige el más simple de operar y de explicar. La **pauta** es el
criterio de qué entra y qué no.

- **Se rompe cuando** se construye una función, una dependencia o una abstracción que
  no responde a ningún punto de la pauta.
- **Se nota** cuando no se puede trazar una pieza del sistema a una línea de la pauta,
  o cuando operar algo exige más pasos de los que la tarea justifica.

## P3 · Validable sin leer código

Los compañeros del grupo y el PM tienen que poder decir "esto funciona" **operando el
sistema** —desde los sitios web o el monitor—, sin abrir el código. Cada requisito de
la pauta debe tener una forma de comprobarse así.

- **Se rompe cuando** verificar que algo cumple obliga a leer el código o los logs del
  servidor.
- **Se nota** cuando alguien del grupo pregunta "¿y esto cómo lo pruebo?" y la única
  respuesta es "mirá el código".

## P4 · Datos personales sin régimen especial (contexto académico)

Los correos y usuarios del login son datos de prueba del grupo. No hay régimen de
retención ni obligación de borrado: se tratan como datos de una tarea, no de
producción. (Esto no baja la guardia sobre **secretos** —claves y API keys— que sí se
cuidan: ver las reglas de desarrollo.)

- **Se rompe cuando** se bloquea o complica una operación invocando una política de
  protección de datos que esta tarea no tiene.
- **Se nota** cuando una decisión de diseño se justifica por "privacidad de datos
  personales" en vez de por la pauta.

## Alcance de la app de administración

`administrasabores.etmk.cl` **administra los usuarios de `sabores.etmk.cl`**: altas,
cambios de clave, reseteo y roles del login de la app de voz/web. Desde el mismo
backoffice se gestionan además los **destinatarios permitidos**, la **configuración**,
los **perfiles** y el **catálogo** (recetas e ingredientes para el costeo). Es la
herramienta operativa del grupo para dejar el sistema listo sin tocar la base a mano.
