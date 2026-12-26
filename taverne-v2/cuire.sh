# OUTILS=<bibliotheque-3d/outils> PONT=<dossier de pont.so> ./cuire.sh P dossier noms...   : cuit les pièces, P à la fois (3 au plus : 2 à 3 Go chacune)
P=$1; export D=$2; shift 2; mkdir -p "$D"; cd "$(dirname "$0")"
printf '%s\n' "$@" | xargs -P "$P" -I{} sh -c 't=$(date +%s); python pieces.py "$D" {} > "$D/{}.log" 2>&1; echo "$(date +%H:%M) $(($(date +%s)-t))s $(grep -h "FAIT\|RAT" "$D/{}.log")"'
