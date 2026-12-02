<!--encabezado-grupo-->
> **Archivo:** `respuestas/0029-clave-inicial.md`  
> **Objetivo:** Resultado: la clave inicial compartida ya no abre el monitor ni la administración.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Salida 0029 — La clave inicial no abre el monitor ni la administración

## 1 · El hueco

El ADR-0004 unificó el login de los tres sitios. El chat tenía **dos** reglas de acceso: el **rol**
y que la cuenta **ya hubiera estrenado su clave**. Al portar la autenticación se llevó la primera y
**se olvidó la segunda**.

Consecuencia concreta: `CLAVE_INICIAL` es **una sola para todo el grupo** y vive en
`/etc/tfc2.env`. El chat obliga a cambiarla antes de dejar entrar. El monitor y la administración
solo verificaban clave + rol, así que **cualquiera con esa clave entraba como el admin que no la
había estrenado** — y la administración hace CRUD de usuarios, de la allowlist del correo y del
catálogo.

## 2 · Alcance real, medido

| Cuenta | Rol | Clave | Expuesta |
|---|---|---|---|
| `ezequiel` | **admin** | **inicial compartida** | **sí** |
| `cristobal`, `jose`, `vendedor`, `comprador` | user | inicial compartida | no: el rol ya los rechaza |
| `fabio`, `gustavo`, `monitor` | admin | propia | no |

**Una sola cuenta.** No porque hubiera otra barrera pensada para esto, sino porque el rol `user` ya
no entra al monitor ni a la administración. Suerte, no diseño.

## 3 · Cómo apareció, y qué dice de las pruebas

**No lo encontró una prueba.** Apareció al **leer la tabla** después de correr el alta en
producción, con el PM ya desplegando. Las 33 pruebas del registro 0028 cubrían el rol, el CSRF y
que no se pisaran claves; ninguna preguntaba *qué pasa con una cuenta que todavía no estrenó la
suya*, porque el estreno era una regla del chat y el chat no se tocó.

Es el tipo de hueco que deja un cambio de este tipo: no está en el código nuevo ni en el viejo,
está en **lo que el viejo hacía y el nuevo no sabía que tenía que hacer**.

## 4 · La ventana de exposición, dicha como fue

Se detectó **antes** de que el reinicio terminara y se avisó de inmediato, pero el PM ya lo había
lanzado: los servicios quedaron unos minutos con el hueco abierto. La mitigación indicada no
esperaba un despliegue — **estrenar la clave de `ezequiel` en el chat**, que cierra el único caso
expuesto en segundos.

## 5 · El arreglo

`sesion.autorizado()` ahora exige, además del rol, que la cuenta **ya haya estrenado su clave**. Y
como eso se relee de la tabla en cada petición, salen dos propiedades:

1. **La clave inicial no abre sesión** en el monitor ni en la administración. No se responde un 403
   mudo: se dice que vaya al chat a definir su clave, y **por qué** (mientras sea compartida,
   cualquiera que la conozca podría entrar como esa persona).
2. **Resetearle la clave a alguien corta su sesión viva** en la siguiente petición. Un reset deja la
   cuenta en estado "clave inicial", así que el mismo mecanismo la expulsa sin esperar las 8 horas.

## 6 · Verificación

```
env -u PG_DSN uv run pytest -q   ->  346 passed, 10 skipped   (venía de 342)
4 pruebas nuevas  ->  la clave inicial no abre ninguno de los dos sitios,
                      y un reset corta la sesion viva en los dos
```

## 7 · Nivel de estado (reglas §7)

**3/3** para el código y las pruebas. **0/3 en servicio**: hay que desplegar y reiniciar
`tfc2-monitor` y `tfc2-admin`. Hasta entonces, lo que cierra el caso es que `ezequiel` estrene su
clave.

## 8 · Lo que conviene hacer igual, independiente de este arreglo

**Que las cuatro cuentas con clave inicial la estrenen o se les resetee.** Una clave compartida
entre cinco personas, escrita en `/etc/tfc2.env`, no es una clave: es un secreto a voces. El
arreglo impide que abra el monitor y la administración, pero **sigue abriendo el chat de esas
cuentas**, y desde el chat se cotiza y se pide aprobación.

Y revisar quiénes son `cristobal` y `jose`: aparecen en la guía de despliegue como logins del sitio
y en ninguna parte se dice quiénes son. Si eran para el docente, conviene que el documento lo diga;
si son restos, darlos de baja — ahora hay un módulo para eso.
