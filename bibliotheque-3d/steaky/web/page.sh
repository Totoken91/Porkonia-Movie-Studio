#!/bin/bash
# usage : page.sh <steaky.glb> <cuisine.jpg> <dossier three (npm)> <page> <peintures> ; le modèle est rangé en texte, un .glb n'étant pas servi à côté d'une page
set -e; I="$(cd "$(dirname "$0")" && pwd)"; mkdir -p "$4"; rm -f "$4"/modele-*.js; cp "$I/index.html" "$I/steaky.js" "$4/"; cp "$2" "$4/cuisine.jpg"; for g in papilles fibres; do cp "$5/grain_$g.png" "$4/grain-$g.png"; done; cp "$3/build/three.module.min.js" "$3/build/three.core.min.js" "$3/examples/jsm/controls/OrbitControls.js" "$4/"
sed "s#'../utils/BufferGeometryUtils.js'#'./BufferGeometryUtils.js'#" "$3/examples/jsm/loaders/GLTFLoader.js" > "$4/GLTFLoader.js"; cp "$3/examples/jsm/utils/BufferGeometryUtils.js" "$4/"
python3 - "$1" "$4" <<'P'
import base64, sys
b = open(sys.argv[1], 'rb').read(); k = 3 * 400000; M = [b[i:i + k] for i in range(0, len(b), k)]; [open(f'{sys.argv[2]}/modele-{i + 1}.js', 'w').write('export default "' + base64.b64encode(x).decode() + '";') for i, x in enumerate(M)]; open(f'{sys.argv[2]}/modele-0.js', 'w').write(f'export const N={len(M)},L={len(b)};')
P
