<!--encabezado-grupo-->
> **Archivo:** `respuestas/0030-arranque-admin.md`  
> **Objetivo:** Resultado: la app de administración arranca, y hay pruebas de arranque que faltaban.  
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".  
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz  
> **Creación:** 20261202 · **Última modificación:** 20261202
<!--/encabezado-grupo-->

# Salida 0030 — La app de administración no arrancaba

## 1 · Qué pasó

Error mío. Al unificar el login (ADR-0004) saqué las constantes `USER`/`PASS` de `admin.py` y dejé
una comprobación que las usaba **dentro de `main()`**:

```python
def main() -> None:
    if not (USER and PASS):          # NameError: name 'USER' is not defined
```

`tfc2-admin` salía con código 1, `systemd` lo reintentaba en bucle (`activating (auto-restart)`) y
`administrasabores.etmk.cl` devolvía **503**. Los otros dos sitios siguieron funcionando.

## 2 · Por qué la suite no lo vio, que es lo que importa

**La suite pasó: 346 pruebas en verde, y el servicio no arrancaba.**

Las pruebas de los canales instancian el `Handler` directamente —que es lo correcto para probar
rutas, roles y CSRF— y por eso **ninguna llamaba a `main()`**, la función que `systemd` ejecuta de
verdad. El hueco no estaba en la lógica: estaba en el arranque, y nada lo miraba.

Tampoco lo habría visto importar el módulo: `from src.canales import admin` funcionaba perfecto. El
fallo solo aparece al **ejecutar** `main()`.

## 3 · El arreglo, y la prueba que faltaba

`main()` ya no comprueba credenciales en el entorno: no tiene. En su lugar avisa si la tabla
**no tiene ningún admin**, que es el caso recuperable pero invisible —la app levanta y nadie puede
entrar— y dice cómo recuperarlo (`tools/usuarios_bootstrap.py`).

Y se agregó `tests/test_arranque_servicios.py`: llama a `main()` de `admin` y de `monitor` con el
servidor sustituido por un doble, así se ejecuta **todo lo que hay antes de `serve_forever()`**.

No prueba qué hace la app. Prueba que **puede arrancar**, que es lo que `systemd` necesita y lo que
ninguna otra prueba miraba. De paso verifica que escuchen en `127.0.0.1` (reglas §9).

## 4 · Verificación

```
env -u PG_DSN uv run pytest -q   ->  350 passed, 10 skipped   (venía de 346)
arranque real como script        ->  src/canales/admin.py levanta y queda sirviendo
4 pruebas nuevas                 ->  main() de los dos canales + el aviso de "sin admins"
```

## 5 · Lo que me llevo

Un cambio que **borra una constante** tiene que buscarla en todo el archivo, no solo donde uno
recuerda haberla usado. El `grep` de confirmación —`grep -n "\bUSER\b\|\bPASS\b"`— lo corrí
**después** de que el servicio se cayera; corrido antes, habría encontrado la línea en un segundo.
