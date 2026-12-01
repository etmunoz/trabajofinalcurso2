<!--encabezado-grupo-->
> **Archivo:** `respuestas/0010-pr-1-sincronizacion-documental.md`
> **Objetivo:** Registro 0010 — resultado de la revisión §8.1 y el merge+deploy del PR #1.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261128 2216 · **Última modificación:** 20261128 2216
<!--/encabezado-grupo-->

# Registro 0010 · Resultado — PR #1 (merge + deploy)

**Fecha:** 2026-11-28. **Primera aplicación real de la regla §8.1.**

## 1. Revisión (§8.1)

**Paso 1 — qué viene:** doc sync, 2 suites nuevas, paridad `requirements.txt`, tooling dev Mac, docstring
`admin.py`. Zonas sensibles: `admin.py`, `requirements.txt`, `deploy/localizar_env_mac.sh` (maneja `.env`).

**Paso 2 — ¿rompe?** (verificado):
- CI del head `7db6024`: `Pruebas (offline)` ✅ · `Escaneo de secretos` ✅.
- Suite reproducida en clon solo-versionado (clave ficticia): **191 passed, 10 skipped**.
- Secret-scan sobre lo versionado: limpio.
- Paridad `requirements.txt` ↔ `pyproject.toml`: **24 = 24**.
- Mergeable `clean`; §8.1 preservada tras el merge de `main`.
- `admin.py`: solo docstring. `localizar_env_mac.sh`: enmascara `PG_DSN`, oculta `KEY/TOKEN/PASS/CLAVE`,
  no toca secretos, hace respaldo; opera solo sobre el `.env` local (nunca commiteado).

**Paso 3 — clasificación: VERDE.** Nit no bloqueante: `localizar_env_mac.sh` se sincroniza al VPS con
`deploy/` aunque es solo-Mac (inofensivo).

## 2. Merge + deploy

- Merge a `main`: commit `f7b0b60` (vía API, `merge_method=merge`).
- `main` local adelantado por fast-forward a `f7b0b60`.
- Deploy: `rsync` del código a la VPS (excluye `.env`, `CREDENCIALES.txt`, `*.sqlite`, bitácora).
- **Sin reinicio de servicios**: el PR no cambia el runtime (docstring + docs + tests + `requirements.txt`,
  que el VPS no usa porque corre con `uv`/`pyproject`). `sudo` en el VPS pide clave; no era necesario.

## 3. Verificación en vivo

```
https://sabores.etmk.cl/          -> 302
https://monitorsabores.etmk.cl/   -> 401
https://administrasabores.etmk.cl/-> 401
admin.py en VPS -> "Catálogo (3 cocinas): listar · crear/editar · borrar" (refleja el PR)
```

## 4. Nota

Si se quisiera que el proceso `tfc2-admin` recargue el archivo (solo cosmético aquí), basta en el VPS:
`sudo systemctl restart tfc2-admin`.
