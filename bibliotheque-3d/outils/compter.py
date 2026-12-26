# combien de triangles : python compter.py noms…
import sys, serie as Z, atelier as A, collections
L = Z.liste()
for n in sys.argv[1:]:
    Z.FIN = Z.REGLAGES.get(n, {}).get('fin', 1); A.neuf(7); L[n][0](); c = collections.Counter()
    for o in A.PIECES: o.data.calc_loop_triangles(); c[o.name.split('.')[0]] += len(o.data.loop_triangles)
    print(n, sum(c.values()), c.most_common(5))
