# v.sh P noms... : aperçus rapides, P à la fois
P=$1; shift; cd "$(dirname "$0")"; export PONT=${PONT:-/tmp/m} LARG=${LARG:-560} SPP=${SPP:-8}
printf "%s\n" "$@" | xargs -P $P -I{} sh -c "timeout 270 python vite.py ../r {} > /tmp/v_{}.log 2>&1; grep -h 'triangles\|vu \|Error\|error' /tmp/v_{}.log | grep -v Warn | cut -c1-200"
