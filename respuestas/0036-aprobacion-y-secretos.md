<!--encabezado-grupo-->
> **Archivo:** `respuestas/0036-aprobacion-y-secretos.md`  
> **Objetivo:** Resultado: el monitor queda solo de observación y la administración recibe aprobar y rotar secretos.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261203
<!--/encabezado-grupo-->

# Salida 0036 — El monitor observa; la administración acciona

## 1 · Primero, la fuga que había en la pantalla

La captura del PM mostraba, bajo un cartel que decía *"los valores sensibles se muestran
enmascarados"*:

```
REDIS_URL   redis://default:<CLAVE-REDACTADA>@nut-milk-xenic-58289.db.redis.io:10484
```

**La contraseña del Redis, en texto plano.** El enmascarado miraba el **nombre** de la clave
(`key`, `pass`, `token`, `dsn`, `clave`) y `REDIS_URL` no contiene ninguna — pero su **valor** lleva
la credencial embebida.

Ahora se mira también el valor: **cualquier URL con credenciales se oculta**, se llame como se
llame. Y lo que no es secreto se sigue leyendo, que enmascarar de más también es un defecto:

```
REDIS_URL        redis://default:<CLAVE-REDACTADA>@nut-milk.redis.io    ->  ••• (55 car.)
CUALQUIER_COSA   amqp://u:p@host:5672/                  ->  ••• (21 car.)
API_BASE         http://127.0.0.1:8820                  ->  http://127.0.0.1:8820
```

> **Para el PM: rotá la clave del Redis.** Estuvo visible en la pantalla y quedó en la captura.
> Ahora se puede hacer desde la administración, sin entrar al servidor.

## 2 · El monitor se quedó sin ninguna acción

Tenía dos: **aprobar** un pedido y **escribir secretos**. Las dos se fueron a la administración.

Las rutas viejas responden **410** diciendo dónde están ahora, en vez de un 404 mudo — por quien
tenga el formulario viejo cargado en una pestaña.

Con eso, *"el monitor observa"* deja de ser una intención y pasa a ser **cierto**: ver y cambiar ya
no conviven en el mismo sitio. Es la misma idea que separó `ver` de `accionar` en el ADR-0004,
llevada hasta el final.

## 3 · Pero aprobar no es un permiso de administrador

Acá estaba la trampa del pedido. La propuesta §1.1 dice que **aprobar descuentos del 10–20 % es lo
propio del supervisor** — y un supervisor **no entra** a la administración. Mudarlo tal cual lo
habría dejado fuera de su propia función, rompiendo un criterio con nota.

Por eso aprobar tiene **su propio rol**:

| rol | `/aprobaciones` | resto de la administración |
|---|---|---|
| `admin` | decide | acciona |
| `supervisor` | **decide** | **no entra** |
| `lector` | ve, no decide | ve |
| `user` | no | no |

Un supervisor entra **únicamente** a esa página, y su barra de navegación solo le ofrece eso: no se
le muestran secciones que va a recibir con 403.

## 4 · Rotar un secreto sin entrar al servidor

Lo que pediste, con cuatro secretos conocidos y, en cada uno, **qué afecta y si hay que reiniciar**
— porque cambiar una clave sin saber eso es la mitad del problema:

| Secreto | A qué afecta |
|---|---|
| `GOOGLE_API_KEY` | router, ReAct y embeddings. Reiniciar `tfc2-api` y `tfc2-langgraph` |
| `API_KEY` | la que exige el gateway; si cambia, los tres sitios dejan de hablarle hasta reiniciar |
| `SMTP_PASS` | el envío de cotizaciones |
| `REDIS_URL` | el índice del RAG; lleva la clave embebida, se guarda completa y nunca se muestra |

El valor **no se muestra nunca, ni mientras se escribe** (`type=password`). Queda en el almacén de
configuración, y `/etc/tfc2.env` sigue teniendo prioridad sobre él — así que si la clave también
está ahí, hay que cambiarla ahí. Está dicho en la pantalla.

## 5 · Un error de orden que cazó una prueba

La primera versión resolvía el permiso general **antes** de la rama de aprobaciones, así que un
supervisor —que no puede *"ver la administración"*— era enviado al login **antes** de llegar a la
página que sí le corresponde.

Lo cazó `test_un_supervisor_decide_y_queda_a_su_nombre`, no el despliegue. El orden del routing
importa cuando un permiso es más angosto que el del sitio que lo contiene.

## 6 · Verificación

```
env -u PG_DSN uv run pytest -q   ->  444 passed, 10 skipped   (venía de 435)
pruebas nuevas                   ->  13  (aprobaciones 7 · enmascarado 4 · monitor sin acciones 2)
campos de secreto en texto plano ->  0
formularios para un lector       ->  0
```

## 7 · Nivel de estado (reglas §7)

**3/3** para el código y las pruebas. **0/3 en servicio**: falta desplegar y reiniciar
`tfc2-monitor` y `tfc2-admin`.
