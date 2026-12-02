<!--encabezado-grupo-->
> **Archivo:** `respuestas/0031-rol-lector.md`  
> **Objetivo:** Resultado: ver y accionar son permisos distintos, y existe el rol de revisión.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Salida 0031 — Ver y accionar son permisos distintos

## 1 · El problema real, que era más grande que dos cuentas

El PM pidió que dos profesores pudieran "mirar pero no accionar". Hasta ayer el permiso era
**binario**: o no veías el monitor y la administración, o los veías **y podías aprobar pedidos,
crear usuarios y editar la allowlist del correo**.

Y quien revisa el trabajo es justamente quien más necesita recorrerlo y menos debería poder
tocarlo. Así que el cambio no son dos usuarios especiales: es **separar ver de accionar**.

## 2 · La matriz, que ahora tiene dos columnas por sitio

| rol | chat | monitor | administración |
|---|---|---|---|
| `admin` | sí | ver + accionar | ver + accionar |
| `supervisor` | sí | ver + accionar | — |
| **`lector`** | sí | **ver** | **ver** |
| `user` | sí | — | — |

`lector` es **`vendedor`** en el dominio del catering: puede cotizar en el chat para **probar** el
sistema, pero no aprueba pedidos. Y **no ve `/config`**, que muestra y escribe secretos: los
nombres de las claves no aportan a una revisión y son superficie de más.

## 3 · Tres niveles, no uno

No alcanza con rechazar el POST. El permiso se nota en tres capas, y cada una tiene prueba:

1. **La interfaz no ofrece lo que va a ser rechazado.** En modo lectura la vista de usuarios tiene
   **0 formularios POST**; los botones de Aprobar/Rechazar no están, y el enlace a `/config`
   tampoco. Ofrecer un botón que devuelve 403 es una trampa, no un permiso.
2. **El servidor rechaza la acción igual.** Las pruebas envían el formulario **con token CSRF
   válido**, para dejar claro que lo que frena al lector es el **permiso** y no el token — y
   verifican que la tabla quedó **idéntica** al estado previo.
3. **El rechazo se explica.** No un 403 mudo: *"puedes recorrer todo, y no ejecutar acciones que
   cambien datos. No es un error: es el permiso con el que se te dio acceso"*.

La única acción que un lector sí puede hacer es **salir**: cerrar su propia sesión no es accionar
sobre el sistema.

## 4 · Verificación

```
env -u PG_DSN uv run pytest -q   ->  365 passed, 10 skipped   (venía de 350)
pruebas nuevas del rol           ->  monitor 4 · administración 5 · script de alta 3
vista de usuarios en modo lectura ->  0 formularios POST
```

El script de alta aprende `USUARIOS_LECTORES`, idempotente y **sin tocar ninguna clave**.

## 5 · Nivel de estado (reglas §7)

**3/3** para el código y las pruebas. **0/3 en servicio**: hay que desplegar, correr el alta con
`USUARIOS_LECTORES` y reiniciar.

## 6 · Pendiente

1. Agregar `USUARIOS_LECTORES=cristobal,jose` a `/etc/tfc2.env`.
2. Desplegar y correr `tools/usuarios_bootstrap.py`.
3. Reiniciar `tfc2-monitor` y `tfc2-admin`.
4. **Resetearles la clave a los dos** desde la administración: siguen con la clave inicial
   compartida, y una cuenta que se le entrega a alguien de afuera no puede tener la clave del
   grupo. Ahora hay módulo para eso.

> Nota: esto interrumpió la fase 1 de la traza (rama `feat/traza-por-paso`, commit `9075b88`), que
> quedó guardada y sigue después.
