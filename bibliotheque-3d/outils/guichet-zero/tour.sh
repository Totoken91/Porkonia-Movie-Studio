# un tour : rendu puis correction des teintes ; $1 échantillons, $2 flou, $3 force
cd .; ECH=$1 python scene.py > /tmp/tour.log 2>&1 || tail -3 /tmp/tour.log; cp rendus/r.npy rendus/r_$4.npy; python teinte.py $2 $3 > /tmp/teinte.log; cat /tmp/teinte.log
