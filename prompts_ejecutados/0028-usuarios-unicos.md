<!--encabezado-grupo-->
> **Archivo:** `prompts_ejecutados/0028-usuarios-unicos.md`  
> **Objetivo:** Prompt de la unificación de usuarios de los tres sitios y el módulo de administración.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Prompt 0028 — Una sola tabla de usuarios para los tres sitios

**Pedido del PM (2026-12-02), literal:**

> quiero que la tabla que se utiliza paea loas usuarios de sabores.etmk.cl se utilice para todos
> los servicios que indicas, ademàs de sabores.etmk.cl tambièn para monitorsabores.etmk.cl y para
> administrasabores.etmk.cl, y que agregues los usuarios monitor a la base con la clave que tiene
> actualmente, y agregues un módulo de administraicòn de usuarios en administrasabores.etmk.cl, y
> a los usuarios gustavo y fabio dejes con mis mismos privilegios. No debes cambiar claves. Crea un
> par de usuarios vendedor y comprador, con claves iniciales que las dejes en el .env, que sirvan
> para probar funcionalidades.

**Siete cosas, y una restricción que manda sobre todo: «No debes cambiar claves».** Eso descartó
la vía fácil —`usuarios.crear()` hace UPSERT y por lo tanto pisa la clave— y obligó a agregar
`usuarios.asegurar()`, que crea **solo si no existe**.

**Lo que el pedido no decía y hubo que resolver:**

- **El orden del despliegue.** Si se cambia el login del monitor antes de dar de alta al usuario
  `monitor` con su clave actual, el PM pierde el acceso al monitor. El alta va primero.
- **CSRF en la administración.** No lo tenía: usaba Basic Auth. Al pasar a cookie de sesión, un
  POST desde otro sitio llevaría la cookie puesta, y esa app hace CRUD de usuarios, de la allowlist
  del correo y del catálogo. Agregarlo dejó de ser opcional.
- **«Comprador» no es un rol del dominio.** La propuesta §1.1 define `vendedor` y `supervisor`. Se
  creó la cuenta con el nombre pedido y el **privilegio mínimo** (`user` → vendedor), y queda dicho
  en vez de inventar un rol que ninguna regla usaría.
