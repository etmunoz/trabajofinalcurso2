#!/usr/bin/env bash
# --8<-- encabezado-grupo
# Archivo: deploy/localizar_env_mac.sh
# Objetivo: Localizar el .env del Mac al aislamiento tfc2 (solo claves NO secretas) para modo desarrollo.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile".
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261128 1900
# Última modificación: 20261128 1900
# --8<-- fin-encabezado-grupo
#
# El .env del clon vino de tarea_2_curso_2 y apunta TODO a ese proyecto (puertos ocupados, PG_DSN a la
# base t2c2 con tablas compartidas, SMTP de la Tarea 2). Este script reescribe SOLO las claves
# no-secretas del aislamiento propio y NO imprime ningún valor secreto.
#
# Guía completa: deploy/ENTORNO-LOCAL-MAC.md
#
# Uso:
#   bash deploy/localizar_env_mac.sh                 # PG local (sin clave) + RAG backend local
#   bash deploy/localizar_env_mac.sh --pg inmem      # sin PostgreSQL: todo en InMem
#   bash deploy/localizar_env_mac.sh --pg keep       # no tocar PG_DSN
#   bash deploy/localizar_env_mac.sh --rag docker    # Redis en Docker (localhost:6379)
#   bash deploy/localizar_env_mac.sh --rag keep      # no tocar RAG_BACKEND/REDIS_*
#   bash deploy/localizar_env_mac.sh --dry-run       # mostrar el plan, sin escribir
set -euo pipefail

RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
ENV_FILE="$RAIZ/.env"
PG_MODO="local"; RAG_MODO="local"; DRY=0

while [ $# -gt 0 ]; do
  case "$1" in
    --pg)      PG_MODO="${2:?falta valor: local|inmem|keep}"; shift 2 ;;
    --rag)     RAG_MODO="${2:?falta valor: local|docker|keep}"; shift 2 ;;
    --dry-run) DRY=1; shift ;;
    -h|--help) sed -n '12,24p' "$0"; exit 0 ;;
    *) echo "Opción desconocida: $1 (usa --help)" >&2; exit 2 ;;
  esac
done
case "$PG_MODO"  in local|inmem|keep) ;; *) echo "--pg debe ser local|inmem|keep" >&2; exit 2 ;; esac
case "$RAG_MODO" in local|docker|keep) ;; *) echo "--rag debe ser local|docker|keep" >&2; exit 2 ;; esac

[ -f "$ENV_FILE" ] || { echo "ERROR: no existe $ENV_FILE (cópialo de .env.example y completa los secretos)" >&2; exit 1; }

# --- claves no-secretas del aislamiento (clave=valor). Nada de aquí es un secreto. ---
PARES=(
  "A2A_BASE=http://127.0.0.1:2027"
  "A2A_GRAFOS_LOCALES=agente_meteorologia,agente_cocinachilena,agente_administrador,meteo_mcp"
  "API_BASE=http://127.0.0.1:8820"
  "WEB_HOST=127.0.0.1"
  "WEB_PORT=8821"
  "MONITOR_HOST=127.0.0.1"
  "MONITOR_PORT=8822"
  "ADMIN_HOST=127.0.0.1"
  "ADMIN_PORT=8823"
  "MODELO_RESPALDO=gemini-3.5-flash"
  "SMTP_USER=sabores@etmk.cl"
  "MAIL_FROM=sabores@etmk.cl"
  "REDIS_INDEX=tfc2_catering_rag"
)
case "$PG_MODO" in
  local) PARES+=("PG_DSN=postgresql://tfc2@127.0.0.1:5432/tfc2") ;;   # trust en local -> sin clave
  inmem) PARES+=("PG_DSN=") ;;
esac
case "$RAG_MODO" in
  local)  PARES+=("RAG_BACKEND=local") ;;
  docker) PARES+=("RAG_BACKEND=redis" "REDIS_URL=redis://localhost:6379") ;;
esac

echo "Localizar .env para desarrollo en el Mac  (pg=$PG_MODO · rag=$RAG_MODO)"
echo "Archivo: $ENV_FILE"
echo

if [ "$DRY" -eq 1 ]; then
  echo "— PLAN (nada se escribe) —"
  for p in "${PARES[@]}"; do
    k="${p%%=*}"; v="${p#*=}"
    antes="$(grep -m1 "^${k}=" "$ENV_FILE" 2>/dev/null | cut -d= -f2- || true)"
    if [ "$k" = "PG_DSN" ] && [ -n "$antes" ]; then antes="$(echo "$antes" | sed -E 's|//[^@]*@|//<cred-oculta>@|')"; fi
    printf '  %-20s %s -> %s\n' "$k" "${antes:-(ausente)}" "${v:-(vacío)}"
  done
  if [ "$RAG_MODO" = "local" ] && grep -qE '^REDIS_URL=' "$ENV_FILE"; then
    echo "  REDIS_URL            se COMENTARÍA (el valor se conserva en el comentario)"
  fi
  echo; echo "Secretos que NO se tocan: GOOGLE_API_KEY, API_KEY, SMTP_PASS, CLAVE_INICIAL, MONITOR_PASS, MCP_BEARER_TOKEN_ENV_VAR, WEB_USUARIOS, WEB_ADMIN"
  exit 0
fi

# El respaldo lleva TODOS los secretos del .env, así que NO puede quedar donde un `git add -A` lo
# alcance. Se escribe fuera del repo; `.gitignore` cubre además el patrón `.env.bak*` por si alguna
# versión anterior dejó uno dentro. (Casi se commitea uno: lo frenó el hook — registro 0035.)
RESPALDO="${TMPDIR:-/tmp}/tfc2-env.bak.$(date +%Y%m%d-%H%M%S)"
cp -p "$ENV_FILE" "$RESPALDO"
echo "Respaldo: $(basename "$RESPALDO")"

TMP="$(mktemp)"; trap 'rm -f "$TMP"' EXIT
cp "$ENV_FILE" "$TMP"

fijar() {  # fijar CLAVE VALOR  — reemplaza la línea si existe, la agrega si no
  local k="$1" v="$2" out; out="$(mktemp)"
  if grep -qE "^${k}=" "$TMP"; then
    awk -v k="$k" -v v="$v" 'BEGIN{FS=OFS="="} $1==k && !done {print k "=" v; done=1; next} {print}' "$TMP" > "$out"
  else
    cp "$TMP" "$out"; printf '%s=%s\n' "$k" "$v" >> "$out"
  fi
  mv "$out" "$TMP"
}

CAMBIOS=0
for p in "${PARES[@]}"; do
  k="${p%%=*}"; v="${p#*=}"
  actual="$(grep -m1 "^${k}=" "$TMP" 2>/dev/null | cut -d= -f2- || true)"
  if [ "$actual" != "$v" ] || ! grep -qE "^${k}=" "$TMP"; then
    fijar "$k" "$v"; CAMBIOS=$((CAMBIOS+1)); echo "  ajustado: $k"
  fi
done

# Con el backend local del RAG hay que COMENTAR REDIS_URL: un REDIS_URL real fuerza el backend
# 'redis' aunque RAG_BACKEND diga 'local' (ver la lógica de BACKEND en src/rag/rag.py).
if [ "$RAG_MODO" = "local" ] && grep -qE '^REDIS_URL=' "$TMP"; then
  sed -i.orig -E 's|^REDIS_URL=|# (localizado para dev en Mac; descomentar para volver a Redis) REDIS_URL=|' "$TMP"
  rm -f "$TMP.orig"; CAMBIOS=$((CAMBIOS+1)); echo "  comentado: REDIS_URL (valor conservado)"
fi

if [ "$CAMBIOS" -eq 0 ]; then
  echo "  (sin cambios: el .env ya estaba localizado)"; rm -f "$RESPALDO"
else
  mv "$TMP" "$ENV_FILE"; trap - EXIT
fi

echo
echo "— Estado del .env (secretos solo por longitud) —"
awk -F= '/^[A-Z_]+=/{
  k=$1; v=substr($0,length(k)+2);
  if (k ~ /KEY|TOKEN|SECRET|CLAVE|PASS|USUARIOS/) printf "  %-22s <oculto, %d chars>\n", k, length(v);
  else if (k == "PG_DSN") { gsub(/\/\/[^@]*@/, "//<cred>@", v); printf "  %-22s %s\n", k, (v==""?"(vacío -> InMem)":v) }
  else printf "  %-22s %s\n", k, v
}' "$ENV_FILE"

echo
echo "Siguiente paso (ver deploy/ENTORNO-LOCAL-MAC.md):"
[ "$PG_MODO" = "local" ] && echo "  1) crear la base local:  createdb -h 127.0.0.1 tfc2  &&  psql -h 127.0.0.1 -d postgres -c 'CREATE ROLE tfc2 LOGIN;'"
[ "$RAG_MODO" = "docker" ] && echo "  1b) Redis:  open -a Docker && docker run -d --name tfc2-redis -p 6379:6379 redis:7-alpine"
echo "  2) uv run langgraph dev --no-browser --host 127.0.0.1 --port 2027"
echo "  3) uv run uvicorn src.api.app:app --host 127.0.0.1 --port 8820"
echo "  4) uv run python src/canales/web.py   (y monitor.py / admin.py)"
echo "  5) uv run python tools/configurar_fichas.py --base http://127.0.0.1:2027 --vigilar"
