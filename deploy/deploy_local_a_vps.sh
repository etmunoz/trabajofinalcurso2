# --8<-- encabezado-grupo
# Archivo: deploy/deploy_local_a_vps.sh
# Objetivo: Desplegar el codigo LOCAL del repo a la VPS (web6), sin secretos ni bitacora.
# Proyecto: Trabajo Final Curso 2 — "Catering Sabores de Chile" (aislado de t2c2-* y recetario-*).
# Grupo del curso: Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
# Creación: 20261128 1509
# Última modificación: 20261203 1609
# --8<-- fin-encabezado-grupo
#!/usr/bin/env bash
# Despliega el codigo del repo local a la VPS (web6). NO sube secretos (.env), BD ni la bitacora.
# Uso:  bash deploy/deploy_local_a_vps.sh
# Luego: reinicia en la VPS los servicios afectados (requiere sudo / administrator).
set -euo pipefail
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
DEST="etmkuseretmk2@etmk.cl:trabajofinalcurso2/"
# Sello de versión: `.git` no viaja a la VPS, así que allá no hay a quién preguntarle qué commit
# está corriendo. Se escribe acá y viaja con el código. Si hay cambios sin commitear queda dicho:
# lo que se despliega NO es exactamente ese commit, y taparlo sería peor que no mostrar nada.
SUCIO=""
[ -n "$(git -C "$RAIZ" status --porcelain)" ] && SUCIO="+cambios-sin-commitear"
printf '%s%s · %s\n' "$(git -C "$RAIZ" rev-parse --short HEAD)" "$SUCIO" \
       "$(date '+%Y-%m-%d %H:%M')" > "$RAIZ/.version"
echo "Desplegando $(cat "$RAIZ/.version")"

rsync -az \
  --exclude ".git" --exclude ".venv" --exclude "logs" --exclude "__pycache__" --exclude "*.pyc" \
  --exclude "*.sqlite" --exclude ".env" --exclude ".env.local" --exclude ".DS_Store" \
  --exclude "CREDENCIALES.txt" --exclude "CLAVE-COORDINADOR.txt" \
  --exclude "prompts_ejecutados" --exclude "respuestas" --exclude "evidencias" \
  --exclude ".langgraph_api" --exclude ".pytest_cache" \
  --exclude "work" --exclude "pruebas_de_voz" \
  --exclude "*.mov" --exclude "*.mp4" --exclude "*.m4a" --exclude "*.wav" \
  -e "ssh -o BatchMode=yes" "$RAIZ/" "$DEST"
echo "OK · codigo desplegado a la VPS: $(cat "$RAIZ/.version")"
echo "Reinicia los servicios afectados, por ejemplo:"
echo "  sudo systemctl restart tfc2-web tfc2-api tfc2-monitor tfc2-langgraph tfc2-fichas"
