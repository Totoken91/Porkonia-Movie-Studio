cd /home/user/work/axes; (python3 expo.py ferme & python3 expo.py coupe; wait) 2>&1 | grep -E "Error|line |triangles"; cd ../web2; python3 p1.py | tail -1 && node s.mjs && python3 p2.py && node e.mjs
