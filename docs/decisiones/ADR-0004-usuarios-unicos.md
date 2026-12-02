<!--encabezado-grupo-->
> **Archivo:** `docs/decisiones/ADR-0004-usuarios-unicos.md`  
> **Objetivo:** Decisión de arquitectura — una sola tabla de usuarios para los tres sitios, con roles.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# ADR-0004 · Una sola tabla de usuarios para los tres sitios

- **Estado:** ACEPTADA (2026-12-02), a pedido del PM.
- **Supera a:** las credenciales por sitio `MONITOR_USER`/`MONITOR_PASS` y `ADMIN_USER`/`ADMIN_PASS`.

## Contexto

Los tres sitios se autenticaban de maneras distintas:

| Sitio | Antes | Quién entraba |
|---|---|---|
| `sabores.etmk.cl` (chat) | sesión + tabla `usuarios` | 5 personas, con rol |
| `monitorsabores.etmk.cl` | **Basic Auth**, una credencial | `monitor` |
| `administrasabores.etmk.cl` | **Basic Auth** | `ADMIN_*`… que **nunca se definieron** |

Al no estar definidas `ADMIN_USER`/`ADMIN_PASS`, la administración **caía a la credencial del
monitor**. Tres consecuencias, de la más grave a la menos:

1. **El permiso de mirar y el de cambiar eran el mismo.** Quien podía ver el panel de operación
   podía, con la misma clave, crear usuarios, editar la allowlist del correo y el catálogo.
2. **Nada quedaba a nombre de nadie.** La aprobación humana —que la pauta pide como control— la
   firmaba `SUPERVISOR_USUARIO`, una variable de entorno: todas las aprobaciones decían lo mismo
   sin importar quién las hubiera hecho.
3. **Dar y quitar acceso eran dos mecanismos distintos**: la tabla para el chat, `/etc/tfc2.env` y
   un reinicio para los otros dos.

## Decisión

**Los tres sitios validan contra `src/config/usuarios.py`.** Lo que distingue a un sitio de otro
es el **rol**, no la credencial:

    rol         chat   monitor   administracion
    admin       si     ver       ver + accionar + aprobar
    supervisor  si     ver       SOLO /aprobaciones
    lector      si     ver       ver                        <- revision (profesores)
    user        si     no        no

**Enmienda del 2026-12-02 (tarde):** el monitor pasó a ser **solo de observación** y las dos
acciones que tenía —**aprobar** un pedido y **escribir secretos**— se mudaron a la administración.
Aprobar, sin embargo, **no es un permiso de administrador**: la propuesta §1.1 dice que aprobar
descuentos del 10–20 % es lo propio del **supervisor**. Por eso tiene su propio rol
(`sesion.ROLES_APROBAR`) y un supervisor entra a `/aprobaciones` **sin** que eso le abra el resto.

**Ver y accionar son permisos distintos** (añadido el 2026-12-02, a pedido del PM). Los profesores
que revisan el trabajo necesitan recorrer el monitor y la administración para comprobar qué se
construyó y que funciona, **sin poder cambiar nada**. Antes la elección era binaria: o no veían
nada, o veían y podían aprobar pedidos y editar datos.

`lector` es `vendedor` en el dominio del catering: puede cotizar en el chat para probar el
sistema, pero no aprueba pedidos. Y no ve `/config`, que muestra y escribe secretos.

La maquinaria compartida vive en [`src/canales/sesion.py`](../../src/canales/sesion.py).

**Las sesiones NO se comparten entre sitios, y es deliberado.** Son tres procesos; cada uno tiene
su cookie y su diccionario en memoria. Lo compartido son las **credenciales y los roles**. Entrar
al monitor no te deja dentro de la administración.

**El rol se relee en cada petición**, no se guarda en la cookie: degradar a alguien le corta el
acceso al instante y no al vencer su sesión.

**Quien aprueba es el usuario conectado.** `SUPERVISOR_USUARIO` queda obsoleta. Sigue siendo el
servidor quien fija el aprobador —nunca el formulario, que es lo que probaba el registro 0021— pero
ahora la firma es de una persona real.

## Consecuencias

**A favor**

- Un solo lugar para dar y quitar acceso, con un módulo de administración en
  `administrasabores.etmk.cl`: alta, cambio de rol, reset de clave y baja.
- Mirar y cambiar vuelven a ser permisos distintos.
- La aprobación humana queda trazable a una persona, que es lo que pide el criterio de control.
- Las claves dejan de estar en `/etc/tfc2.env` en texto plano: van hasheadas con PBKDF2 y salt por
  usuario. **No hay forma de verlas**, solo de resetearlas.

**En contra, y hay que decirlo**

- **La administración ahora depende de que PostgreSQL responda.** Antes su clave estaba en el
  entorno, así que entraba aunque la base estuviera caída. Hoy, si PostgreSQL no está, el almacén
  cae a InMem (reglas §3.1) y la tabla de usuarios aparece **vacía**: nadie entra. Es una
  degradación *segura* —no abre la puerta, la cierra—, pero deja la administración inaccesible
  justo cuando uno querría mirar. Mitigación disponible: `tools/usuarios_bootstrap.py` recrea el
  acceso desde el entorno sin tocar nada más.
- **El CSRF pasó de recomendable a imprescindible** en la administración: con Basic Auth ya hacía
  falta, pero con cookie de sesión el navegador la adjunta solo en una petición de otro sitio. Se
  agregó en el mismo cambio, a los 14 formularios.
- Hay que **dar de alta al usuario del monitor conservando su clave actual** antes de cambiar el
  login, o el PM pierde el acceso. Lo hace `tools/usuarios_bootstrap.py`, que nunca pisa la clave
  de un usuario existente.

## Alternativas descartadas

- **Definir `ADMIN_USER`/`ADMIN_PASS` y quedarse ahí.** Arreglaba el permiso compartido con dos
  líneas, pero dejaba tres mecanismos de acceso, las claves en texto plano en `/etc/tfc2.env` y la
  aprobación sin nombre propio.
- **Compartir la sesión entre los tres sitios** (Redis o cookie de dominio). Más complejidad y más
  superficie: un robo de cookie abriría los tres. No hay ningún requisito de "entrar una sola vez".
