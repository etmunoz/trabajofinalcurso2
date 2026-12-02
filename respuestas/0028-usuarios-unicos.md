<!--encabezado-grupo-->
> **Archivo:** `respuestas/0028-usuarios-unicos.md`  
> **Objetivo:** Resultado: una sola tabla de usuarios para los tres sitios, con roles y módulo de administración.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Salida 0028 — Una sola tabla de usuarios, con roles

Decisión en [ADR-0004](../docs/decisiones/ADR-0004-usuarios-unicos.md).

## 1 · Lo que había, que era peor de lo que parecía

| Sitio | Antes | Quién entraba |
|---|---|---|
| `sabores.etmk.cl` | sesión + tabla `usuarios` | 5 personas, con rol |
| `monitorsabores.etmk.cl` | **Basic Auth**, una credencial | `monitor` |
| `administrasabores.etmk.cl` | **Basic Auth** | `ADMIN_*`… que **nunca se definieron** |

`ADMIN_USER`/`ADMIN_PASS` estaban vacías, así que la administración **caía a la credencial del
monitor**: quien podía *mirar* el panel podía además *cambiar* usuarios, la allowlist del correo y
el catálogo. **Mirar y cambiar eran el mismo permiso.**

## 2 · Lo que quedó

Los tres validan contra `src/config/usuarios.py`. Lo que distingue un sitio de otro es el **rol**:

    admin       -> los tres sitios, incluida la administración y /config (escribe secretos)
    supervisor  -> el chat y el monitor (puede aprobar); NO la administración
    user        -> solo el chat; en el dominio del catering es 'vendedor'

Maquinaria compartida en [`src/canales/sesion.py`](../src/canales/sesion.py).

**El rol se relee en cada petición**, no se guarda en la cookie: degradar a alguien le corta el
acceso al instante y no al vencer su sesión. Hay una prueba que lo fija.

**Las sesiones no se comparten, a propósito.** Son tres procesos, cada uno con su cookie. Lo
compartido son las credenciales y los roles. Entrar al monitor no te deja en la administración.

## 3 · Lo que el pedido no decía y hubo que resolver

### El orden importa, y podía costar el acceso

Si se cambia el login del monitor **antes** de dar de alta al usuario `monitor` con su clave
actual, el PM se queda afuera. Por eso el alta va primero, y la hace
[`tools/usuarios_bootstrap.py`](../tools/usuarios_bootstrap.py), que lee `MONITOR_USER`/`MONITOR_PASS`
del entorno y crea el usuario **con esa misma clave**, sin mostrarla ni cambiarla.

### «No debes cambiar claves» descartó el camino fácil

`usuarios.crear()` hace **UPSERT**: si el usuario existe, le **reemplaza la clave**. Usarlo en el
script habría pisado la clave de quien ya la tenía elegida. Se agregó `usuarios.asegurar()`, que
crea **solo si no existe**, y la prueba `test_no_toca_la_clave_de_un_usuario_que_ya_existe` lo fija.

La misma trampa estaba en la administración: dar de alta un nombre repetido le cambiaba la clave a
su dueño sin avisar. Ahora avisa y no lo hace.

### La administración no tenía CSRF

Usaba Basic Auth. Al pasar a cookie de sesión, cualquier sitio podría enviarle un POST y el
navegador adjuntaría la cookie — y esa app hace CRUD de usuarios, de la allowlist del correo y del
catálogo. Se agregó el token a los **14 formularios** y se valida en todo POST. Es lo que Fabio ya
había hecho en el monitor (registro 0021); aquí faltaba.

### «Comprador» no es un rol de este sistema

La propuesta §1.1 define **`vendedor`** y **`supervisor`**, y `rol_de()` resuelve cualquier otro rol
a `vendedor` por privilegio mínimo. Se creó la cuenta con el nombre pedido y rol `user`, que en el
dominio **es un vendedor**. Queda dicho en vez de inventar un rol que ninguna regla usaría: si hace
falta un comprador de verdad (ver sus propias cotizaciones y nada más), es otro trabajo.

### La aprobación humana pasó a tener nombre

Antes el aprobador salía de `SUPERVISOR_USUARIO`: **todas** las aprobaciones decían lo mismo sin
importar quién las hiciera. Ahora es el **usuario conectado**. Sigue fijándolo el servidor y no el
formulario —que es lo que probaba el registro 0021— pero la firma es de una persona real, que es lo
que el criterio de control de la pauta quiere ver. `SUPERVISOR_USUARIO` queda obsoleta.

## 4 · El módulo de administración de usuarios

En `administrasabores.etmk.cl` → **Usuarios**: alta, **cambio de rol**, reset de clave y **baja**,
con el estado de cada cuenta y cuándo cambió. Dos guardas que impiden dejar el sistema inservible:

- **nadie se da de baja a sí mismo**, y
- **el último admin no se puede degradar ni borrar** — por web no habría vuelta atrás.

No existe forma de **ver** una clave: se guardan con PBKDF2 y salt por usuario. Solo resetearlas.

## 5 · Verificación

```
env -u PG_DSN uv run pytest -q   ->  342 passed, 10 skipped   (main venía de 310)
33 pruebas nuevas o reescritas   ->  monitor 11 · administración 13 · script de alta 9
formularios POST sin token CSRF  ->  0 en src/canales/admin.py
.env en el commit                ->  0 (gitignored; las claves de prueba no se versionan)
```

La app de administración **no tenía ninguna prueba** antes de esto.

## 6 · Nivel de estado (reglas §7)

**3/3** para el código y las pruebas. **0/3 en servicio**: nada de esto está desplegado todavía.

## 7 · Pendiente, y el orden NO es opcional

1. **Desplegar** (`bash deploy/deploy_local_a_vps.sh`).
2. **Antes de reiniciar**, en la VPS: `uv run python -m tools.usuarios_bootstrap`. Da de alta a
   `monitor` con su clave actual, sube a `admin` a gustavo y fabio, y crea `vendedor` y `comprador`.
   Conviene mirar primero con `--simular`.
3. **Recién entonces** reiniciar `tfc2-web tfc2-monitor tfc2-admin`.

Si se reinicia antes del paso 2, **el monitor queda sin acceso** hasta correrlo.

Las claves de prueba están en el `.env` local (ignorado por git) y hay que copiarlas a
`/etc/tfc2.env`: `CLAVE_PRUEBA_VENDEDOR` y `CLAVE_PRUEBA_COMPRADOR`. También conviene agregar
`USUARIOS_ADMIN=ezequiel,gustavo,fabio`.

> **Un riesgo que conviene saber** (está en el ADR): la administración ahora depende de PostgreSQL.
> Si la base no responde, el almacén cae a InMem, la tabla aparece **vacía** y nadie entra. Es una
> degradación segura —cierra la puerta, no la abre— pero deja la administración inaccesible justo
> cuando uno querría mirar. Se recupera corriendo el script de alta.
