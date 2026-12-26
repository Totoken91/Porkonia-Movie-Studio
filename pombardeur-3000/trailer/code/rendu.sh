# deux ouvriers : prennent les plans de la file, dans l'ordre
un(){ while :; do n=$( ( flock 9; head -1 f/file; sed -i 1d f/file ) 9>f/verrou ); [ -z "$n" ] && { [ -f f/stop ] && break; sleep 5; continue; }; set -- $n; echo "DEBUT $1 $(date +%T)" >> f/rendu.log; TH=2 python3 film.py $1 ${6:-960} ${7:-720} ${2:-12} x/$1 ${3:-} ${4:-} ${5:-} 2>&1 | grep --line-buffered -E "IMG|Error|line [0-9]+|Killed" >> f/rendu.log; echo "FINI $1 $(date +%T)" >> f/rendu.log; done; }
un & un & wait
