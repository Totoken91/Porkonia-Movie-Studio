"""Photos de Steaky. usage : images.py <steaky.blend> <peintures> <dossier> <largeur> <échantillons> vue…
vues au comptoir : portrait yeux viande langue ; en studio : face trois_quarts profil dos leche clin"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, scene as S, steaky as K, film
DECOR = {'portrait': ((-.17, -.66, .34), (.055, .0, .135), 42, 9, (0, -.02, .16)), 'yeux': ((-.05, -.40, .33), (0, .09, .25), 62, 11, (0, .05, .25)), 'viande': ((-.22, -.34, .27), (-.07, .08, .18), 70, 11, (-.07, .06, .19)), 'langue': ((.16, -.52, .27), (.015, -.10, .06), 62, 11, (.015, -.12, .07))}
c = (0, -.02, .135); STUDIO = {'face': ((0, -1.05, .30), c), 'trois_quarts': ((-.70, -.80, .36), c), 'profil': ((1.05, -.10, .24), c), 'dos': ((.50, .95, .40), c), 'leche': ((-.25, -1.0, .30), c), 'clin': ((-.25, -1.0, .30), c)}
blend, D, ou, W, N = *sys.argv[1:4], *map(int, sys.argv[4:6]); os.makedirs(ou, exist_ok=True)
for lieu, V in ((True, DECOR), (False, STUDIO)):
    vues = [v for v in sys.argv[6:] if v in V]
    if not vues: continue
    s, cam, r = S.monter(blend, D, W, W * 3 // 4, N, decor=lieu); s.cycles.use_light_tree = False; s.cycles.adaptive_threshold = .02
    for v in vues:
        if lieu: S.viser(cam, *V[v])
        else: S.viser(cam, *V[v], 58, 0); film.pose(r, {'leche': 4.0, 'clin': 6.36}.get(v, 0.))
        s.render.filepath = f'{ou}/{v}.png'; bpy.ops.render.render(write_still=True)
