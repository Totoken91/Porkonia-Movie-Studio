"""Les matières calculées des citoyens : peau, feutrine, jean, jersey, corne, laiton, œil, poils."""
import bpy
def lin(h): h = h.lstrip('#'); return tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))
class M:
    """Petit constructeur de nœuds : m = M('nom') ; m.b est le Principled."""
    def __init__(s, nom, **k):
        s.m = bpy.data.materials.new(nom); s.m.use_nodes = True; s.N, s.L = s.m.node_tree.nodes, s.m.node_tree.links; s.b = s.N['Principled BSDF']; s.met(s.b, **k)
    def met(s, n, **k):
        for a, v in k.items():
            i = n.inputs[a.replace('_', ' ')]
            if isinstance(v, bpy.types.NodeSocket): s.L.new(v, i)
            else: i.default_value = (*v, 1) if i.type == 'RGBA' and len(v) == 3 else v
        return n
    def n(s, t, sortie=0, props={}, **k):
        x = s.N.new('ShaderNode' + t)
        for a, v in props.items(): setattr(x, a, v)
        s.met(x, **k); return x.outputs[sortie]
    def attr(s, nom, vec=False): return s.n('Attribute', 'Vector' if vec else ('Color' if nom.startswith('c_') else 'Fac'), {'attribute_name': nom})
    def attr_brin(s, nom): return s.n('Attribute', 'Color', {'attribute_name': nom})
    def math(s, op, a, b=0., c=None):
        x = s.N.new('ShaderNodeMath'); x.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, bpy.types.NodeSocket): s.L.new(v, x.inputs[i])
            else: x.inputs[i].default_value = v
        return x.outputs[0]
    def bruit(s, f, det=3, vec=None, rug=.55, dist=0):
        x = s.n('TexNoise', 0, Scale=f, Detail=det, Roughness=rug, Distortion=dist, Vector=vec if vec is not None else s.objet()); return x
    def objet(s): return s.attr('repos', True)      # la position dans la pose de base : la matière suit la peau quand le personnage bouge
    def rampe(s, x, *pts):
        r = s.N.new('ShaderNodeValToRGB'); s.L.new(x, r.inputs[0]); e = r.color_ramp.elements
        while len(e) < len(pts): e.new(.5)
        for q, (p, c) in zip(e, pts): q.position = p; q.color = (*((c,) * 3 if isinstance(c, (int, float)) else c), 1)
        return r.outputs[0]
    def mel(s, fac, a, b, mode='MIX'):
        x = s.N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = mode; x.clamp_factor = True
        for i, v in ((0, fac), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket): s.L.new(v, x.inputs[i])
            else: x.inputs[i].default_value = (*v, 1) if i else v
        return x.outputs[2]
    def bosse(s, h, dist, force=1., suite=None):
        x = s.N.new('ShaderNodeBump'); x.inputs['Distance'].default_value = dist; x.inputs['Strength'].default_value = force; s.L.new(h, x.inputs['Height'])
        if suite: s.L.new(suite, x.inputs['Normal'])
        s.L.new(x.outputs[0], s.b.inputs['Normal']); return x.outputs[0]
    def sep(s, v): x = s.N.new('ShaderNodeSeparateXYZ'); s.L.new(v, x.inputs[0]); return x.outputs
def peau(nom, grain=1., sale=0., sss=.35):
    m = M(nom); c, k = m.attr('c_peau'), m.attr('corne'); t = m.bruit(28, 4); c = m.mel(m.math('MULTIPLY', m.math('SUBTRACT', t, .35), .55), c, m.mel(1, c, lin('#E8867C'), 'MULTIPLY'))
    f = m.bruit(140, 3); c = m.mel(m.math('MULTIPLY', m.math('SUBTRACT', f, .5), 1.2 * grain), c, m.mel(1, c, lin('#D88078'), 'MULTIPLY'))
    if sale: c = m.mel(m.rampe(m.bruit(9, 6, rug=.7), (.52, 0.), (.75, sale)), c, m.mel(1, c, lin('#9A7560'), 'MULTIPLY'))
    st = m.n('TexWave', 1, {'bands_direction': 'Z'}, Vector=m.objet(), Scale=60., Distortion=6., Detail=3.); cor = m.mel(st, lin('#2E1D16'), lin('#5B4032')); c = m.mel(k, c, cor)
    v = m.n('TexVoronoi', 0, Vector=m.objet(), Scale=520.); w = m.n('TexVoronoi', 0, {'feature': 'DISTANCE_TO_EDGE'}, Vector=m.objet(), Scale=210.)
    n = m.bosse(v, .0006, .35 * grain); n = m.bosse(m.rampe(w, (0, 0.), (.12, 1.)), .0006, .45 * grain, n); m.bosse(m.bruit(70, 4), .0012, .45 * grain, n)
    r = m.math('ADD', .36, m.math('MULTIPLY', m.bruit(60, 3), .22)); r = m.math('ADD', r, m.math('MULTIPLY', k, -.12))
    m.met(m.b, Base_Color=c, Roughness=r, Subsurface_Weight=m.math('MULTIPLY', m.math('SUBTRACT', 1., k), sss), Subsurface_Radius=(1, .32, .2), Subsurface_Scale=.014, Coat_Weight=.12, Coat_Roughness=.3); return m.m
def feutre(nom, attr=None, coul=None, f=1.):
    m = M(nom); c = m.attr(attr) if attr else coul; t = m.bruit(420 * f, 5, rug=.75, dist=1.6); g = m.bruit(26, 4); c0 = c if attr else m.mel(1, coul, coul)
    c = m.mel(m.rampe(t, (.3, .75), (.62, 0.)), c0, m.mel(1, c0, (.42, .36, .36), 'MULTIPLY')); c = m.mel(m.math('MULTIPLY', g, .35), c, m.mel(1, c, (.72, .66, .66), 'MULTIPLY'))
    m.met(m.b, Base_Color=c, Roughness=1., Sheen_Weight=.7, Sheen_Roughness=.45, Specular_IOR_Level=.1); n = m.bosse(t, .0022, .8); m.bosse(m.bruit(60, 4), .003, .5, n); return m.m
def jean(nom, coul='#1F4478', usure=.7):
    m = M(nom); x, y, _ = m.sep(m.attr('q', True)); e = m.attr('usure'); d = m.n('TexNoise', 0, Vector=m.objet(), Scale=300., Detail=2.); k = 2 * 3.14159 / .0017
    tw = m.math('ADD', m.math('MULTIPLY', m.math('SINE', m.math('MULTIPLY', m.math('ADD', x, m.math('MULTIPLY', y, .8)), k)), .5), .5); base = m.mel(m.math('MULTIPLY', m.math('ADD', tw, m.math('SUBTRACT', d, .5)), .42), lin(coul), lin('#A9C0DC'))
    gr = m.bruit(14, 5, rug=.65); base = m.mel(m.math('MULTIPLY', m.rampe(gr, (.42, 0.), (.72, 1.)), .30 * usure), base, lin('#8FB0D6')); base = m.mel(m.math('MULTIPLY', m.math('MULTIPLY', e, m.math('ADD', .35, gr)), .85 * usure), base, lin('#C9D9EA'))
    m.met(m.b, Base_Color=base, Roughness=.88, Sheen_Weight=.15, Specular_IOR_Level=.25); n = m.bosse(tw, .0004, .8); m.bosse(m.bruit(90, 4), .0015, .35, n); return m.m
def jersey(nom, a='#EDE8DC', b='#1F3358', pas=.044, part=.45, manches=False):
    m = M(nom); x, y, _ = m.sep(m.attr('q', True)); s = m.attr('raie')
    if manches:      # corps et manches sont deux pièces : la limite est nette, soulignée par la couture
        xb, yb, _ = m.sep(m.attr('qb', True)); f = m.attr('bras'); k = m.math('LESS_THAN', f, 0.); mix = lambda a, b: m.math('ADD', m.math('MULTIPLY', a, m.math('SUBTRACT', 1., k)), m.math('MULTIPLY', b, k)); x, y, s = mix(x, xb), mix(y, yb), mix(s, m.attr('raieb')); cout = m.math('LESS_THAN', m.math('ABSOLUTE', f), .0012)
    fr = m.math('FRACT', m.math('DIVIDE', s, pas)); w = .02
    r = m.math('SUBTRACT', m.rampe(fr, (0., 0.), (w, 1.)), m.rampe(fr, (part, 0.), (part + w, 1.))); c = m.mel(r, lin(a), lin(b)); k = 2 * 3.14159
    v = m.math('ABSOLUTE', m.math('SINE', m.math('ADD', m.math('MULTIPLY', x, k / .0052), m.math('MULTIPLY', m.math('SINE', m.math('MULTIPLY', y, k / .0026)), .55)))); c = m.mel(m.math('MULTIPLY', m.math('SUBTRACT', 1., v), .45), c, m.mel(1, c, (.45, .43, .45), 'MULTIPLY'))
    c = m.mel(m.math('MULTIPLY', m.bruit(20, 4), .25), c, m.mel(1, c, (.7, .66, .6), 'MULTIPLY')); c = m.mel(m.math('MULTIPLY', cout, .6), c, (.05, .06, .09)) if manches else c; m.met(m.b, Base_Color=c, Roughness=.95, Sheen_Weight=.3, Specular_IOR_Level=.2); n = m.bosse(v, .0009, .7); m.bosse(m.bruit(260, 4), .0008, .4, n); return m.m
def cote(nom, coul, pas=.0052, laine=False):
    """Bord-côte et tricot : des côtes qui suivent l'attribut q."""
    m = M(nom); x, y, _ = m.sep(m.attr('q', True)); k = 6.2832; v = m.math('ABSOLUTE', m.math('SINE', m.math('ADD', m.math('MULTIPLY', x, k / pas / 2), m.math('MULTIPLY', m.math('SINE', m.math('MULTIPLY', y, k / pas * 2 if not laine else k / pas * 1.1)), .55 if not laine else .9)))); c = lin(coul) if isinstance(coul, str) else coul; c = m.mel(m.math('MULTIPLY', m.math('SUBTRACT', 1., v), .6), c, tuple(a * .42 for a in c)) if not isinstance(c, bpy.types.NodeSocket) else c
    m.met(m.b, Base_Color=c, Roughness=1., Sheen_Weight=.35, Specular_IOR_Level=.15); n = m.bosse(v, .0010 if not laine else .0022, .8); m.bosse(m.bruit(320, 4), .0009, .5, n); return m.m
def tissu(nom, coul, motif=None, coul2='#F1EADC', trame=.0014, brillant=0., pas=.05):
    """Coton, drap ou toile, uni ou à motif : pois, raies, carreaux, fleurs, camouflage."""
    m = M(nom); q = m.attr('q', True); x, y, _ = m.sep(q); a, b = lin(coul), lin(coul2); c = m.mel(1, a, a); k = 6.2832 / trame
    if motif == 'pois': v = m.n('TexVoronoi', 0, Vector=q, Scale=1 / pas, Randomness=0.); c = m.mel(m.rampe(v, (.27, 1.), (.29, 0.)), a, b)
    elif motif == 'raies': c = m.mel(m.math('LESS_THAN', m.math('FRACT', m.math('DIVIDE', x, pas)), .46), a, b)
    elif motif == 'carreaux': f = lambda t: m.math('LESS_THAN', m.math('FRACT', m.math('DIVIDE', t, pas)), .5); c = m.mel(m.math('MULTIPLY', m.math('ADD', f(x), f(y)), .5), a, b)
    elif motif == 'camo': o = m.objet(); c = m.mel(m.rampe(m.bruit(11, 3), (.50, 0.), (.52, 1.)), a, b); c = m.mel(m.rampe(m.bruit(14, 3, dist=.6), (.56, 0.), (.58, 1.)), c, lin('#2C2A1E'))
    t = m.math('MULTIPLY', m.math('ADD', m.math('SINE', m.math('MULTIPLY', x, k)), m.math('SINE', m.math('MULTIPLY', y, k))), .25); c = m.mel(m.math('ADD', .16, m.math('MULTIPLY', t, .5)), c, m.mel(1, c, (.52, .50, .52), 'MULTIPLY')); c = m.mel(m.math('MULTIPLY', m.bruit(20, 4), .30), c, m.mel(1, c, (.70, .67, .66), 'MULTIPLY'))
    m.met(m.b, Base_Color=c, Roughness=.86 - .45 * brillant, Sheen_Weight=.35 * (1 - brillant), Specular_IOR_Level=.25 + .25 * brillant); n = m.bosse(t, .0005, .7); m.bosse(m.bruit(240, 4), .0007, .35, n); return m.m
def satin(nom, coul):
    """Le satin pailleté des Ranga Boyz : des sequins ronds, chacun un peu penché."""
    m = M(nom); q = m.attr('q', True); v = m.n('TexVoronoi', 0, Vector=q, Scale=165., Randomness=.18); al = m.n('TexVoronoi', 1, Vector=q, Scale=165., Randomness=.18); r, g, _ = m.sep(al); c = lin(coul); d = m.rampe(v, (.42, 1.), (.50, 0.)); f = m.mel(r, tuple(min(1, a * 1.5 + .06) for a in c), tuple(a * .55 for a in c)); base = m.mel(d, tuple(a * .30 for a in c), f)
    m.met(m.b, Base_Color=base, Metallic=m.math('MULTIPLY', d, .72), Roughness=m.math('ADD', .16, m.math('MULTIPLY', g, .22)), Sheen_Weight=.1); x = m.N.new('ShaderNodeCombineXYZ'); m.L.new(m.math('MULTIPLY', m.math('SUBTRACT', r, .5), .55), x.inputs[0]); m.L.new(m.math('MULTIPLY', m.math('SUBTRACT', g, .5), .55), x.inputs[2]); ge = m.N.new('ShaderNodeNewGeometry'); ad = m.N.new('ShaderNodeVectorMath'); m.L.new(ge.outputs['Normal'], ad.inputs[0]); m.L.new(x.outputs[0], ad.inputs[1]); no = m.N.new('ShaderNodeVectorMath'); no.operation = 'NORMALIZE'; m.L.new(ad.outputs[0], no.inputs[0]); m.bosse(d, .0005, .5, no.outputs[0]); return m.m
def cuir(nom, coul, rug=.42): m = M(nom); g = m.bruit(90, 4); w = m.n('TexVoronoi', 0, {'feature': 'DISTANCE_TO_EDGE'}, Vector=m.objet(), Scale=260.); m.met(m.b, Base_Color=m.mel(m.math('MULTIPLY', g, .6), lin(coul), tuple(a * .5 for a in lin(coul))), Roughness=rug, Coat_Weight=.15); n = m.bosse(m.rampe(w, (0, 0.), (.12, 1.)), .0005, .5); m.bosse(g, .0008, .3, n); return m.m
def paille(nom, coul='#E3BE72'): m = M(nom); x, y, _ = m.sep(m.attr('q', True)); k = 6.2832; a = m.math('SINE', m.math('MULTIPLY', y, k / .0052)); b = m.math('SINE', m.math('ADD', m.math('MULTIPLY', x, k / .011), m.math('MULTIPLY', m.math('SIGN', a), 1.57))); t = m.math('ADD', m.math('MULTIPLY', m.math('ABSOLUTE', a), .7), m.math('MULTIPLY', b, .3)); m.met(m.b, Base_Color=m.mel(t, tuple(v * .45 for v in lin(coul)), lin(coul)), Roughness=.6); m.bosse(t, .0014, .8); return m.m
def fourrure_base(nom, coul): return cote(nom, coul, .012, True)
def laiton(nom='laiton', coul='#C99A45'):
    m = M(nom); g = m.bruit(120, 4); m.met(m.b, Base_Color=m.mel(m.rampe(g, (.45, 0.), (.75, .7)), lin(coul), lin('#6B4A20')), Metallic=1., Roughness=m.math('ADD', .18, m.math('MULTIPLY', g, .3))); m.bosse(m.bruit(300, 3), .0004, .3); return m.m
def coton(nom, coul): m = M(nom, Base_Color=lin(coul), Roughness=.8, Sheen_Weight=.3); return m.m
def oeil(nom, iris='#5A3A1E', bord='#24140A', blanc='#F4EEE6', pup=.34, ir=.62, rose=.25):
    """L'attribut « a » donne l'angle depuis le regard, « d » la direction autour de la pupille."""
    m = M(nom); a = m.math('MULTIPLY', m.attr('a'), 1 / 1.6); d = m.attr('q', True); f = m.n('TexNoise', 0, Vector=d, Scale=9., Detail=4., Distortion=.4); u = lambda x: x / 1.6
    i = m.mel(m.rampe(f, (.35, 0.), (.68, 1.)), lin(bord), lin(iris)); i = m.mel(m.rampe(a, (u(pup), .75), (u(pup) + .09, 0.)), i, m.mel(1, lin(iris), (1.6, 1.5, 1.2), 'MULTIPLY')); i = m.mel(m.rampe(a, (u(ir) - .05, 0.), (u(ir) - .005, 1.)), i, lin(bord))
    v = m.bruit(38, 5, rug=.7, dist=2.); b = m.mel(m.math('MULTIPLY', m.rampe(a, (.45, 0.), (.95, 1.)), m.math('MULTIPLY', v, rose * 2)), lin(blanc), lin('#D98A80')); c = m.mel(m.rampe(a, (u(ir) - .006, 0.), (u(ir) + .012, 1.)), i, b); c = m.mel(m.rampe(a, (u(pup) - .008, 1.), (u(pup) + .008, 0.)), c, (.004, .004, .005))
    m.met(m.b, Base_Color=c, Roughness=.25, Coat_Weight=1., Coat_Roughness=.015, Subsurface_Weight=.05, Subsurface_Scale=.004); return m.m
def poil(nom, coul=None, rug=.35, var=.25, attr=False, transp=0.):
    m = M(nom); m.N.remove(m.b); h = m.N.new('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'COLOR'; c = m.attr_brin('c_poil') if attr else lin(coul); i = m.n('HairInfo', 'Random')
    if not attr: c = m.mel(i, m.mel(1, c, (1 - var * 1.4,) * 3, 'MULTIPLY'), m.mel(1, c, (1 + var,) * 3, 'MULTIPLY'))
    m.met(h, Color=c, Roughness=rug, Radial_Roughness=.5, IOR=1.5); o = h.outputs[0]
    if transp: x = m.N.new('ShaderNodeMixShader'); t = m.N.new('ShaderNodeBsdfTransparent'); x.inputs[0].default_value = transp; m.L.new(o, x.inputs[1]); m.L.new(t.outputs[0], x.inputs[2]); o = x.outputs[0]
    m.L.new(o, m.N['Material Output'].inputs[0]); return m.m
def laine(nom, coul=None, attr=False):
    m = M(nom); c = m.attr_brin('c_poil') if attr else lin(coul); m.met(m.b, Base_Color=c, Roughness=1., Sheen_Weight=.5, Specular_IOR_Level=.05); return m.m
