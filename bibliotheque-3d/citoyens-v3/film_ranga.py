"""Le film de la danse. python film_ranga.py dossier_des_blend dossier_images [part/parts] [largeur] [échantillons]     images NNNN.png, 25 par seconde ; reprend là où il s'est arrêté.
UN_SUR=12 ne sort qu'une image sur 12 ; NU=1 enlève le décor et SEUL=0 suit un seul danseur, pour contrôler le mouvement. Le son : extrait du morceau à partir de DEPART (voir montage_ranga.sh)."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import danse_ranga as D
IPS, B0, B1 = 25, -1., 34.2; NB = round((B1 - B0) * D.P * IPS); DEPART = D.PH + (D.DEBUT + B0) * D.P; lis = D.doux
PLANS = [      # jusqu'au temps ; position, visée, focale selon l'avancée u du plan
 (8, lambda u: ((.10 - .2 * u, -6.6 + .7 * u, 1.05), (0, .3, 1.10), 41)),
 (16, lambda u: ((-3.5 + 2.9 * lis(0, 1, u), -5.3 - 1.0 * u, 2.4 - 1.25 * lis(0, 1, u)), (-.25 + .25 * u, .2, 1.02), 36 + 2 * u)),
 (20, lambda u: ((.75 - .5 * u, -3.8 + .15 * u, 1.42), (.0, -.2, 1.06), 34)),
 (24, lambda u: ((.9 - .5 * u, -5.9, 1.25), (.02, .2, 1.10), 38)),
 (28, lambda u: ((-1.5 + 3.0 * u, -5.7, 1.35), (-.20 + .4 * u, .1, .98), 38)),
 (99, lambda u: ((0, -6.3 + 3.3 * lis(.12, .90, u), 1.10 + .20 * lis(.1, .9, u)), (0, 0, 1.06 + .30 * lis(.1, .9, u)), 40))]
if __name__ == '__main__':
    SRC, OUT = sys.argv[1:3]; k, n = (int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '0/1').split('/')); W = int(sys.argv[4]) if len(sys.argv) > 4 else 768; N = int(sys.argv[5]) if len(sys.argv) > 5 else 10
    import bpy, bouge, scene_neige as S; NU = 'NU' in os.environ; s, cam = S.monter(W, W * 3 // 4, N, nu=NU); s.render.threads_mode = 'FIXED'; s.render.threads = max(1, 4 // n); os.makedirs(OUT, exist_ok=True); dt = 1 / IPS; T = []; pas = int(os.environ.get('UN_SUR', 1))
    for i, q in enumerate(D.QUI):
        if 'SEUL' in os.environ and str(i) not in os.environ['SEUL']: continue
        A = bouge.charger(f'{SRC}/{q}.blend'); T.append((A, A.jouer([D.danser(i, B0 + (f - 12) * dt / D.P) for f in range(NB + 12)], dt)[12:]))
    for f in range(0, NB, pas):
        o = f'{OUT}/{f:04d}.png'
        if f // pas % n != k or os.path.exists(o): continue
        b = B0 + f * dt / D.P; a = B0
        for e, c in PLANS:
            if b < e: break
            a = e
        S.viser(cam, *(c((b - a) / (min(e, B1) - a)) if 'SEUL' not in os.environ else ((D.racine(int(os.environ['SEUL'][0]), b)[0], -3.4, 1.2), (D.racine(int(os.environ['SEUL'][0]), b)[0], .2, .9), 42))); S.flocons(f * dt)
        for A, L in T: A.poser(L[f])
        s.cycles.seed = f; s.render.filepath = os.path.abspath(o); bpy.ops.render.render(write_still=True)
    print('images', NB, 'son à partir de', round(DEPART, 3), 's')
