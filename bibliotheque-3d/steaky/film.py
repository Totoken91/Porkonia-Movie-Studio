"""Courte séquence : Steaky cligne, regarde la balance, se lèche et fait un clin d'œil.
usage : film.py <steaky.blend> <peintures> <dossier> <largeur> <échantillons> <début> <fin> [pas]"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, scene as S, steaky as K
IPS, DUREE = 25, 7.6
def doux(t, *c):
    """Valeur entre des clés (instant, valeur), départ et arrivée en douceur."""
    if t <= c[0][0]: return c[0][1]
    for (a, x), (b, y) in zip(c, c[1:]):
        if t <= b: u = (t - a) / (b - a); u = u * u * (3 - 2 * u); return x + (y - x) * u
    return c[-1][1]
def cligne(t, *instants): return 1 - max([math.exp(-((t - i) / .062) ** 4) for i in instants] + [0])
def pose(r, t):
    B = r.pose.bones; souffle = math.sin(t * 2 * math.pi / 3.1)
    gx = doux(t, (1.05, 0), (1.22, 17), (2.45, 17), (2.62, 0), (3.2, 0), (3.45, -4), (5.1, -4), (5.3, 0)); gy = doux(t, (1.05, 0), (1.22, 3), (1.75, 3), (1.85, -1), (2.45, -1), (2.62, 0), (3.2, 0), (3.5, -20), (4.0, -8), (4.9, -8), (5.2, 0))
    o = cligne(t, .75, 2.52, 5.28); joie = doux(t, (3.5, 0), (3.9, .5), (4.8, .5), (5.1, 0)); clin = doux(t, (6.05, 0), (6.17, 1), (6.62, 1), (6.80, 0))
    g, d = o * (1 - joie), o * (1 - joie) * (1 - clin); K.regard(r, (g, d), (gx, gy), 1 + .0 * clin)
    B['tete'].rotation_euler = (math.radians(.7 * souffle + doux(t, (3.3, 0), (3.8, -3.), (4.6, -3.), (5.05, 2.5), (5.3, 0))), math.radians(doux(t, (1.1, 0), (1.4, 2.5), (2.4, 2.5), (2.75, 0), (6.0, 0), (6.2, 4), (6.7, 4), (7.0, 0))), math.radians(doux(t, (1.1, 0), (1.45, 5), (2.4, 5), (2.8, 0))))
    e = 1 + .006 * souffle + doux(t, (5.02, 0), (5.10, -.022), (5.24, .012), (5.4, 0)); B['corps'].scale = (1 / math.sqrt(e), e, 1 / math.sqrt(e))
    for k in range(10):
        u = k / 9; ret = .05 * k; s = t - ret       # le bout suit avec un peu de retard
        leve = doux(s, (3.0, 0), (3.75, 1), (4.35, 1.08), (4.72, 0)); rebond = math.exp(-max(s - 4.72, 0) * 6) * math.sin(max(s - 4.72, 0) * 22) * (s > 4.72)
        lape = math.sin((t - 3.6) * 9.5 - u * 2.2) * doux(t, (3.6, 0), (3.85, 1), (4.3, 1), (4.5, 0))
        x = LEVE[k] * leve + max(0, 5 * u * rebond) + 5 * u * lape + .9 * u * (1 + math.sin(t * 2.1 - u * 3)) * (1 - min(leve, 1)) + 1.8 * clin * u
        z = 7 * u * math.sin((t - 3.5) * 5.2 - u) * doux(t, (3.5, 0), (3.8, 1), (4.4, 1), (4.7, 0)) + 2.2 * u * math.sin(t * 1.7 - u * 2.5) * (1 - min(leve, 1)) * doux(t, (0, 0), (.6, 1), (7.0, 1), (7.5, 0))
        B[f'langue_{k}'].rotation_euler = (math.radians(x), 0, math.radians(z))
LEVE = (0, 13, 17, 19, 18, 16, 15, 15, 14, 12)
ZONE = (.16, .68, .04, .95)
if __name__ == '__main__':
    blend, D, ou, W, N, a, b = *sys.argv[1:4], *map(int, sys.argv[4:8]); pas = int(sys.argv[8]) if len(sys.argv) > 8 else 1; os.makedirs(ou, exist_ok=True)
    s, cam, r = S.monter(blend, D, W, W * 3 // 4, N); s.cycles.use_light_tree = False; s.cycles.adaptive_threshold = .03; s.cycles.max_bounces = 7; s.cycles.transmission_bounces = 7
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 95
    S.viser(cam, (-.13, -.68, .328), (.050, 0, .143), 42, 9, (0, -.02, .17)); R = s.render
    if a == 0:      # le plan entier, une fois : ensuite seule la zone de Steaky est recalculée
        pose(r, 0); R.filepath = f'{ou}/fond.png'; R.image_settings.file_format = 'PNG'; s.cycles.samples = 96; bpy.ops.render.render(write_still=True); s.cycles.samples = N; R.image_settings.file_format = 'JPEG'
    R.use_border = True; R.border_min_x, R.border_max_x, R.border_min_y, R.border_max_y = ZONE
    for f in range(a, b, pas):
        nom = f'{ou}/{f:04d}.jpg'
        if os.path.exists(nom): continue
        t = f / IPS; pose(r, t); s.render.filepath = nom; bpy.ops.render.render(write_still=True)
