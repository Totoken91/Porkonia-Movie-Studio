"""Le vocabulaire « Frutiger Aero » du rendu Canal Pork digicam (18 déc. 2026) : ce que partagent l'intro et les titrages.
Le futur optimiste du milieu des années 2000 (Vista, Wii, iPod, Windows Live), fait proprement : un ciel au-dessus des
nuages, du verre et du gel brillants, des rubans de lumière soyeux, une typo humaniste. Un seul objet fort à la fois, une
lumière cohérente (le soleil en haut à gauche), pas d'empilement de motifs (pas de poissons, de nuées de bulles, d'herbe
plaquée : c'est le « Frutiger slop » que Kenny ne veut pas).

    ciel(zoom, dx, dy)                     le ciel de Porkonia (ciel/ciel_2004.jpg, mer de nuages en volume) cadré en 1440 x 1080
    gel(texte, taille, teinte, only=i)     des lettres en GEL brillant (bordeaux : la chaîne ; glace : les titres)
    couronne(taille)                       la couronne de la chaîne en gel doré cerclé de blanc (l'intro la pose sur le P)
    rubans(t, W, H, ...)                   les rubans de lumière (aurore de Vista) : des centaines de fils de soie additifs
    humaniste(texte, taille, poids, ...)   la typo claire (Hind, une humaniste proche de Frutiger), avec son ombre douce
    reflet(L, u)                           le reflet qui passe en biais sur un calque (gel, couronne)
    bulles(frame, t, t0, t1, zone)         quelques bulles de savon irisées qui montent (quelques-unes, jamais une nuée)
Les calques sont des y2k_titles.Layer (prémultipliés) : on les pose avec y2k_titles.put.

Les titrages (y2k_titles.title / name_tag / card renvoient ici) :
    titre(frame, t, a, b, "Intitulé", "TITRE")          chapitre ou lieu, en bas à gauche : intitulé en capitales fines, titre
                                                          en gel nacré qui sort lettre par lettre en rebondissant, ruban de
                                                          lumière derrière, reflet, un éclat ; il repart en sens inverse
    nom(frame, t, a, b, "Rôle", "NOM", x, y)            un nom incrusté (rôle, nom en gel nacré)
    titre_musique(frame, t, a, b, [("Casa", "aqua"), ("déraille", "rose")], "Artistes", "mention")
                                                          le TITRE DE LA MUSIQUE en grand au début d'un clip (gel bonbon cerclé
                                                          de blanc, rubans, quelques bulles, les artistes dessous)
    carte(frame, t, a, b, "TITRE", "sous-titre", bg)    écran titre plein cadre : ciel (ou l'image en verre dépoli), rubans, titre
    generique(frame, t, a, b, "Titre", "Artistes", "mention")   un générique plus discret, en bas à gauche
Pas de pastille ni d'orbe avec le logo dedans, ni dans l'intro ni dans les titrages (Kenny : « pas fan de cet axe »,
18 déc. 2026 ; l'orbe de verre façon Vista a été retirée du code).
Différent du rendu VHS exprès (Kenny, 18 déc. 2026) : pas de cochon qui tourne, pas de fente, pas de filet d'or.
Toujours sans boîte ni bandeau derrière le texte (règle de la chaîne).
"""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
import y2k_titles as T

HERE = os.path.dirname(os.path.abspath(__file__))
POL = os.path.join(HERE, "polices")
F_ROUND = os.path.join(POL, "MPLUSRounded1c-Black.ttf")
F_HUM = {300: os.path.join(POL, "Hind-Light.woff"), 500: os.path.join(POL, "Hind-Medium.woff"), 600: os.path.join(POL, "Hind-SemiBold.woff")}
CIEL = os.path.join(HERE, "ciel", "ciel_2004.jpg")
F32 = np.float32
LIGHT = np.array([-0.55, -0.68, 0.48], F32); LIGHT /= np.linalg.norm(LIGHT)     # le soleil : en haut à gauche (y vers le bas)

def _cl(x): return min(max(x, 0.0), 1.0)
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ------------------------------------------------------------------------------------------------ le ciel ---------
_ciel = {}
def ciel(zoom=1.0, dx=0.0, dy=0.0, W=1440, H=1080):
    """le ciel au-dessus des nuages, cadré : zoom 1 = l'image 1440 x 1080 au centre de la plaque 1800 x 1350 (marge pour
    bouger) ; dx, dy : décalage en pixels de sortie. RGB uint8."""
    if "img" not in _ciel: _ciel["img"] = cv2.imread(CIEL)[..., ::-1].copy()
    src = _ciel["img"]; sh, sw = src.shape[:2]
    s = (W / 1440) * zoom * 1440 / 1800 * 1.25                                        # échelle plaque → sortie
    M = np.float32([[s, 0, W / 2 + dx - s * sw / 2], [0, s, H / 2 + dy - s * sh / 2]])
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


# ------------------------------------------------------------------------------------------------ le gel ----------
TEINTES = {
    #          haut de la lettre       bas (la lumière qui traverse)   contour             lueur
    "bordeaux": ((0.40, 0.015, 0.07), (0.88, 0.16, 0.25), (0.16, 0.00, 0.035), (1.0, 1.0, 1.0)),
    "glace":    ((0.10, 0.40, 0.78), (0.55, 0.90, 1.00), (0.02, 0.10, 0.32), (1.0, 1.0, 1.0)),
    "citron":   ((0.25, 0.55, 0.05), (0.75, 0.98, 0.35), (0.06, 0.20, 0.02), (1.0, 1.0, 1.0)),
    "nacre":    ((0.70, 0.80, 0.94), (1.00, 1.00, 1.00), (0.05, 0.15, 0.42), (1.0, 1.0, 1.0)),
    "rose":     ((0.72, 0.03, 0.42), (1.00, 0.52, 0.80), (0.30, 0.00, 0.16), (1.0, 0.85, 0.95)),
    "aqua":     ((0.00, 0.42, 0.72), (0.35, 0.95, 1.00), (0.00, 0.16, 0.36), (0.85, 1.0, 1.0)),
    "or":       ((0.78, 0.45, 0.02), (1.00, 0.93, 0.48), (0.38, 0.18, 0.00), (1.0, 0.95, 0.80)),
}
def _gel_shade(mb, mf, ss, size, teinte, shadow=True, blanc=0.0):
    """l'ombrage du gel sur une forme (masque mb en définition ss fois plus fine ; mf : la forme entière, pour le dégradé)."""
    h, w = mb.shape
    D = ndi.distance_transform_edt(mb).astype(F32) / ss                                 # profondeur dans la lettre (px de sortie)
    D = cv2.resize(D, (w // ss, h // ss), interpolation=cv2.INTER_AREA)
    m = cv2.resize(mb.astype(F32), (w // ss, h // ss), interpolation=cv2.INTER_AREA)
    rows = np.nonzero(cv2.resize(mf.astype(F32), (w // ss, h // ss), interpolation=cv2.INTER_AREA).max(1) > 0.3)[0]
    y0, y1 = int(rows[0]), int(rows[-1]); hh, ww = m.shape
    bev = max(size * 0.10, 2.0)
    hgt = np.clip(D / bev, 0, 1); pillow = (1 - (1 - hgt) ** 2) * bev * 0.9             # bord arrondi (un coussin)
    gy, gx = np.gradient(cv2.GaussianBlur(pillow, (0, 0), 0.6))
    n = np.dstack([-gx, -gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    diff = np.clip(n @ LIGHT, 0, 1)
    v = np.clip((np.arange(hh, dtype=F32)[:, None] - y0) / max(y1 - y0, 1), 0, 1) * np.ones((1, ww), F32)
    top, bot, edge, glowc = (np.array(c, F32) for c in TEINTES[teinte])
    base = top * (1 - v[..., None] ** 1.3) + bot * v[..., None] ** 1.3                 # la lumière traverse le bas
    col = base * (0.62 + 0.55 * diff[..., None])
    col = col * (0.55 + 0.45 * sstep(0.0, 1.6, D))[..., None]                            # le bord s'assombrit (épaisseur du gel)
    spec = np.clip(diff - 0.80, 0, 1) ** 1.5 * 2.6                                       # petits éclats sur le bord éclairé
    col = col + spec[..., None]
    # la calotte de brillance : blanche en haut, s'arrête net un peu au-dessus du milieu (ligne légèrement courbe)
    xs = np.linspace(-1, 1, ww, dtype=F32)[None, :]
    line = 0.50 + 0.05 * np.cos(xs * np.pi * 0.5)
    inner = sstep(bev * 0.30, bev * 0.70, D)
    cap = (v < line) * (0.88 - 0.62 * (v / line)) * sstep(0.0, 0.03, line - v) * inner
    col = col * (1 - cap[..., None]) + cap[..., None]
    rim = sstep(0.55, 1.0, v) * np.clip(1 - D / (bev * 0.8), 0, 1) * (n[..., 1] > 0.15) * 0.45   # reflet du ciel dans le bas
    col = col + rim[..., None] * np.array([0.70, 0.85, 1.0], F32)
    # les couches : ombre, lueur blanche, contour, gel
    rgb = np.zeros((hh, ww, 3), F32); A = np.zeros((hh, ww), F32)
    stroke = np.clip(cv2.GaussianBlur(m, (0, 0), 0.8) * 1.9, 0, 1)
    if shadow:
        mm = m if blanc <= 0 else np.clip(cv2.dilate(m, np.ones((int(2 * blanc * size) | 1,) * 2, np.uint8)), 0, 1)
        sh = np.clip(cv2.GaussianBlur(np.roll(np.roll(mm, int(size * 0.07), 0), int(size * 0.04), 1), (0, 0), size * 0.07), 0, 1) * 0.45
        rgb, A = T.over(rgb, A, np.array([0.0, 0.04, 0.16], F32) * sh[..., None], sh)
    gl = np.clip(cv2.GaussianBlur(m, (0, 0), size * 0.14) * 0.85, 0, 1) * 0.55
    rgb, A = T.over(rgb, A, glowc * gl[..., None], gl)
    if blanc > 0:                                                                        # le contour d'autocollant
        Do = cv2.resize(ndi.distance_transform_edt(~mb).astype(F32) / ss, (ww, hh), interpolation=cv2.INTER_AREA)
        bw = blanc * size
        ring = np.clip(bw + 1.6 - Do + 0.5, 0, 1); white = np.clip(bw - Do + 0.5, 0, 1)
        rgb, A = T.over(rgb, A, edge * ring[..., None], ring)
        wcol = np.ones(3, F32) * (0.88 + 0.12 * (1 - v[..., None]))
        rgb, A = T.over(rgb, A, wcol * white[..., None], white)
    rgb, A = T.over(rgb, A, edge * stroke[..., None], stroke)
    rgb, A = T.over(rgb, A, np.clip(col, 0, 1) * m[..., None], m)
    L = T.Layer(rgb, A, m); L.y0, L.y1 = y0, y1
    return L


_gel = {}
def gel(s, size, teinte="bordeaux", tracking=0.02, only=None, shadow=True, blanc=0.0):
    """des lettres en gel brillant : bord arrondi éclairé d'en haut à gauche, calotte de brillance blanche sur le haut,
    lumière qui traverse le bas, fin contour sombre, lueur blanche et ombre douce. only=i : la lettre i seule, à sa place.
    blanc > 0 : un contour blanc épais façon autocollant (en fraction de la taille), cerné d'un fin trait sombre.
    Renvoie un Layer (avec .pad, .adv, .y0, .y1 comme y2k_titles.text_layer)."""
    key = (s, int(size), teinte, tracking, only, shadow, blanc)
    if key in _gel: return _gel[key]
    ss = 3; font = ImageFont.truetype(F_ROUND, int(size * ss))
    d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    adv = [d0.textlength(c, font=font) + tracking * size * ss for c in s]
    pad = int(size * 0.55 * ss); w = int(sum(adv) + 2 * pad); h = int(size * 1.35 * ss + 2 * pad)
    big = Image.new("L", (w, h), 0); db = ImageDraw.Draw(big); x = pad
    full = Image.new("L", (w, h), 0); dfu = ImageDraw.Draw(full)
    for i, (c, a) in enumerate(zip(s, adv)):
        dfu.text((x, pad), c, font=font, fill=255)
        if only is None or i == only: db.text((x, pad), c, font=font, fill=255)
        x += a
    mb = np.array(big) > 127; mf = np.array(full) > 127
    L = _gel_shade(mb, mf, ss, size, teinte, shadow, blanc); L.pad = pad // ss; L.adv = sum(adv) / ss
    _gel[key] = L
    return L


_cour = {}
def couronne(size, blanc=0.05):
    """la couronne de la chaîne (le cochon de Porkonia est couronné), en gel doré cerclé de blanc : un bandeau, cinq
    pointes terminées par des perles, un joyau au milieu. size : largeur en px. Layer centré (L.w / 2, L.h / 2)."""
    key = (int(size), blanc)
    if key in _cour: return _cour[key]
    ss = 3; S_ = size * ss; pad = int(size * 0.30 * ss); w = int(S_ + 2 * pad); h = int(S_ * 0.78 + 2 * pad)
    im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im)
    x0, x1 = pad, pad + S_; yb0, yb1 = pad + S_ * 0.52, pad + S_ * 0.74           # le bandeau
    d.rounded_rectangle((x0, yb0, x1, yb1), radius=int(S_ * 0.05), fill=255)
    tips = [(0.06, 0.20), (0.28, 0.08), (0.50, 0.00), (0.72, 0.08), (0.94, 0.20)]     # les pointes (x, y du sommet)
    for i, (tx, ty) in enumerate(tips):
        cx = x0 + tx * S_; top = pad + ty * S_ + S_ * 0.07
        half = S_ * (0.115 if i in (0, 4) else 0.13)
        d.polygon([(cx - half, yb0 + 2), (cx, top), (cx + half, yb0 + 2)], fill=255)
        r = S_ * 0.055; d.ellipse((cx - r, top - r * 1.6, cx + r, top + r * 0.4), fill=255)   # la perle
    mb = np.array(im) > 127
    L = _gel_shade(mb, mb, ss, size * 0.55, "or", True, blanc)
    _cour[key] = L
    return L


# ------------------------------------------------------------------------------------------------ la typo claire --
_hum = {}
def humaniste(s, size, weight=300, col=(1.0, 1.0, 1.0), tracking=0.0, ombre=(0.02, 0.10, 0.30), lueur=0.0):
    """texte en Hind (humaniste proche de Frutiger), avec une ombre douce pour se lire sur le ciel ou sur l'image."""
    key = (s, int(size), weight, col, tracking, ombre, lueur)
    if key in _hum: return _hum[key]
    ss = 2; font = ImageFont.truetype(F_HUM[weight], int(size * ss))
    d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    adv = [d0.textlength(c, font=font) + tracking * size * ss for c in s]
    pad = int(size * 0.6 * ss); w = int(sum(adv) + 2 * pad); h = int(size * 1.5 * ss + 2 * pad)
    im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im); x = pad
    for c, a in zip(s, adv): d.text((x, pad), c, font=font, fill=255); x += a
    m = cv2.resize(np.array(im).astype(F32) / 255, (w // ss, h // ss), interpolation=cv2.INTER_AREA)
    rows = np.nonzero(m.max(1) > 0.3)[0]; y0, y1 = (int(rows[0]), int(rows[-1])) if len(rows) else (0, m.shape[0] - 1)
    rgb = np.zeros(m.shape + (3,), F32); A = np.zeros(m.shape, F32)
    if ombre is not None:
        sh = np.clip(cv2.GaussianBlur(np.roll(m, max(int(size * 0.06), 1), 0), (0, 0), max(size * 0.08, 1.0)) * 1.4, 0, 1) * 0.55
        rgb, A = T.over(rgb, A, np.array(ombre, F32) * sh[..., None], sh)
    if lueur > 0:
        g = np.clip(cv2.GaussianBlur(m, (0, 0), size * 0.25) * 1.5, 0, 1) * lueur
        rgb, A = T.over(rgb, A, np.ones(3, F32) * g[..., None], g)
    rgb, A = T.over(rgb, A, np.array(col, F32) * m[..., None], m)
    L = T.Layer(rgb, A, m); L.pad = pad // ss; L.adv = sum(adv) / ss; L.y0, L.y1 = y0, y1
    _hum[key] = L
    return L


# ------------------------------------------------------------------------------------------------ le reflet ------
def reflet(L, u, largeur=0.22, force=0.85, angle=0.55):
    """le reflet blanc qui traverse un calque en biais (u de 0 à 1) ; à passer en add= de y2k_titles.put."""
    if L.fill is None or u <= 0 or u >= 1: return None
    h, w = L.a.shape; yy, xx = np.mgrid[0:h, 0:w].astype(F32)
    pos = -0.35 * w + u * 1.7 * w
    band = np.exp(-(((xx + yy * angle) - pos) / (largeur * h)) ** 2)
    return band * L.fill * force


# ------------------------------------------------------------------------------------------------ les rubans -----
def _bez(P, s):
    P = np.asarray(P, F32); u = s[:, None]
    return (1 - u) ** 3 * P[0] + 3 * (1 - u) ** 2 * u * P[1] + 3 * (1 - u) * u ** 2 * P[2] + u ** 3 * P[3]

RUBANS = [   # points de contrôle (fractions de l'image), largeur (fraction de la hauteur), couleurs (début, milieu, fin), phase
    dict(P=[(-0.08, 0.80), (0.25, 0.42), (0.62, 0.92), (1.10, 0.30)], w=0.10, cols=((0.85, 1.0, 0.95), (0.45, 0.95, 1.0), (0.70, 1.0, 0.55)), ph=0.0),
    dict(P=[(-0.10, 0.55), (0.30, 0.95), (0.70, 0.25), (1.08, 0.62)], w=0.07, cols=((1.0, 1.0, 1.0), (0.55, 0.85, 1.0), (0.40, 0.75, 1.0)), ph=1.7),
    dict(P=[(-0.05, 0.98), (0.35, 0.70), (0.75, 1.05), (1.05, 0.72)], w=0.05, cols=((0.65, 1.0, 0.70), (0.85, 1.0, 1.0), (0.55, 0.90, 1.0)), ph=3.1),
]
def rubans(t, W=1440, H=1080, reveal=1.0, force=1.0, defs=RUBANS, fils=34, scale=1.0, offset=(0.0, 0.0)):
    """les rubans de lumière soyeux (l'aurore de Vista) : chaque ruban est fait de fils fins, additifs (plus clairs là où ils se
    croisent quand le ruban vrille). reveal : part du ruban déjà dessinée (de gauche à droite). Renvoie une couche de lumière
    float RGB (H x W) à AJOUTER à l'image (0-1)."""
    hs, ws = H // 2, W // 2
    acc = np.zeros((hs * ws, 3), F32)
    for k, R in enumerate(defs):
        P = [((px + 0.02 * np.sin(t * 0.6 + R["ph"] + i)) * scale + offset[0], (py + 0.03 * np.sin(t * 0.45 + R["ph"] * 1.3 + i * 2)) * scale + offset[1])
             for i, (px, py) in enumerate(R["P"])]
        ns = 1500; s = np.linspace(0, 1, ns, dtype=F32)
        C = _bez(P, s) * np.array([ws, hs], F32)
        Tg = np.gradient(C, axis=0); Tg /= np.linalg.norm(Tg, axis=1, keepdims=True) + 1e-6
        N = np.stack([-Tg[:, 1], Tg[:, 0]], 1)
        wid = R["w"] * hs * np.clip(np.sin(np.pi * s), 0, 1) ** 0.7
        tw = np.cos(2 * np.pi * (s * 1.4 - t * 0.22) + R["ph"])                           # le ruban vrille
        c0, c1, c2 = (np.array(c, F32) for c in R["cols"])
        colr = np.where((s < 0.5)[:, None], c0 + (c1 - c0) * (s / 0.5)[:, None], c1 + (c2 - c1) * ((s - 0.5) / 0.5)[:, None])
        vis = np.clip((reveal * 1.15 - s) / 0.15, 0, 1) * np.clip(np.sin(np.pi * s), 0, 1) ** 0.5          # se dessine de gauche à droite, fins douces
        for j in range(fils):
            u = j / (fils - 1) - 0.5
            pts = C + N * (wid * u * tw)[:, None] + N * (wid * 0.08 * np.sin(s * 23 + j * 1.7 + t))[:, None]
            xi = np.round(pts[:, 0]).astype(np.int32); yi = np.round(pts[:, 1]).astype(np.int32)
            ok = (xi >= 0) & (xi < ws) & (yi >= 0) & (yi < hs)
            a = (0.045 + 0.07 * (abs(u) > 0.44)) * vis * force                           # les bords du ruban un peu plus marqués
            np.add.at(acc, yi[ok] * ws + xi[ok], colr[ok] * a[ok, None])
    img = acc.reshape(hs, ws, 3)
    img = cv2.GaussianBlur(img, (0, 0), 0.7) + cv2.GaussianBlur(img, (0, 0), 6) * 0.7 + cv2.GaussianBlur(img, (0, 0), 18) * 0.35
    return cv2.resize(img, (W, H), interpolation=cv2.INTER_LINEAR)


# ------------------------------------------------------------------------------------------------ les titrages ----
def _letters(s, size, teinte, blanc=0.0):
    """les lettres d'un mot en gel, chacune seule à sa place : (calque, x du centre, y du centre) dans le repère du mot."""
    key = ("lettres", s, int(size), teinte, blanc)
    if key in _gel: return _gel[key]
    out = []
    for i, ch in enumerate(s):
        if ch == " ": continue
        L = gel(s, size, teinte, only=i, blanc=blanc); cols = np.nonzero(L.a.max(0) > 0.02)[0]
        if not len(cols): continue
        x0, x1 = int(cols[0]), int(cols[-1]) + 1
        sub = T.Layer(L.rgb[:, x0:x1].copy(), L.a[:, x0:x1].copy(), L.fill[:, x0:x1].copy())
        out.append((sub, (x0 + x1) / 2, L.h / 2))
    _gel[key] = out
    return out

def _scaled(L, sc):
    if abs(sc - 1) < 0.01: return L
    w, h = max(int(L.w * sc), 1), max(int(L.h * sc), 1)
    return T.Layer(cv2.resize(L.rgb, (w, h), interpolation=cv2.INTER_AREA), cv2.resize(L.a, (w, h), interpolation=cv2.INTER_AREA),
                   None if L.fill is None else cv2.resize(L.fill, (w, h), interpolation=cv2.INTER_AREA))

def _ein(x): return _cl(x) ** 3
def _eout(x): return 1 - (1 - _cl(x)) ** 3
def _ease(x): x = _cl(x); return x * x * (3 - 2 * x)

def _pop_word(frame, s, size, teinte, x, y, ti, to, t0=0.0, stagger=0.035, sweep_at=None, blanc=0.0, dur=0.28):
    """pose le mot en gel lettre par lettre : chaque lettre gonfle avec un rebond (entrée), puis dégonfle (sortie, à
    l'envers). x, y : coin haut gauche du mot entier (repère de gel()). Renvoie le calque du mot (pour placer la suite)."""
    W_ = gel(s, size, teinte, blanc=blanc); Ls = _letters(s, size, teinte, blanc); n = len(Ls)
    for j, (L, cx, cy) in enumerate(Ls):
        sc = T._back((ti - t0 - j * stagger) / dur, 2.3) * (1 - _ein((to - (n - 1 - j) * 0.025) / 0.22))
        if sc <= 0.02: continue
        LL = _scaled(L, sc)
        gl = reflet(LL, sweep_at, largeur=0.30, force=0.6) if sweep_at is not None and 0 < sweep_at < 1 else None
        T.put(frame, LL, x + cx - LL.w / 2, y + cy - LL.h / 2, min(1.0, sc * 2), add=gl)
    return W_

def _ruban_titre(frame, x0, x1, yc, h, ti, to, t, force=0.9):
    """un petit ruban de lumière soyeux derrière le texte, qui se dessine depuis le début de la ligne."""
    H_, W_ = frame.shape[:2]
    rv = _eout((ti - 0.15) / 0.55); f = force * (1 - _ease(to / 0.35))
    if rv <= 0 or f <= 0.01: return
    y0, y1 = int(max(yc - 2.2 * h, 0)), int(min(yc + 2.2 * h, H_)); xa, xb = int(max(x0 - h, 0)), int(min(x1 + 2.5 * h, W_))
    if y1 - y0 < 8 or xb - xa < 8: return
    w, hh = (xb - xa) // 2 * 2, (y1 - y0) // 2 * 2
    d = [dict(P=[(0.02, 0.62), (0.30, 0.30), (0.62, 0.80), (1.0, 0.40)], w=0.22, cols=((1.0, 1.0, 1.0), (0.55, 0.92, 1.0), (0.70, 1.0, 0.65)), ph=0.4),
         dict(P=[(0.0, 0.45), (0.35, 0.85), (0.70, 0.25), (1.0, 0.62)], w=0.12, cols=((0.85, 1.0, 1.0), (0.60, 0.85, 1.0), (0.85, 1.0, 1.0)), ph=2.2)]
    lum = rubans(t, w, hh, reveal=rv, force=f, defs=d, fils=22)
    sub = frame[y0:y0 + hh, xa:xa + w].astype(F32) / 255
    frame[y0:y0 + hh, xa:xa + w] = (np.clip(sub + lum * 0.85, 0, 1) * 255).astype(np.uint8)

def titre(frame, t, a, b, lab, tit, x=None, y=None):
    """le titrage de chapitre ou de lieu (au moins 2 s) : entrée sur ~0,8 s, sortie sur les 0,55 dernières secondes."""
    if t < a or t > b: return frame
    H, W = frame.shape[:2]; k = min(W / 768, H / 576); ti, to = t - a, t - (b - 0.55)
    x0 = 34 * k if x is None else x; yc = (H - 132 * k) if y is None else y + 40 * k
    R = 4 * k; ocx, ocy = x0 + R, yc
    tx = x0
    TT = gel(tit, 38 * k, "nacre")
    _ruban_titre(frame, ocx, tx + TT.adv, yc + 6 * k, 22 * k, ti, to, t)
    LL = humaniste(lab.upper(), 12 * k, 600, tracking=0.22)
    al = _ease((ti - 0.12) / 0.30) * (1 - _ease((to - 0.10) / 0.30))
    if al > 0: T.put(frame, LL, tx - LL.pad + (1 - _eout((ti - 0.12) / 0.4)) * 18 * k, yc - 26 * k - (LL.y1 - LL.y0) - LL.y0, al)
    n = len(tit.replace(" ", "")); sw = (ti - (0.25 + 0.035 * n + 0.15)) / 0.65
    _pop_word(frame, tit, 38 * k, "nacre", tx - TT.pad, yc - 22 * k - TT.y0, ti, to, t0=0.20, sweep_at=sw)
    v = (ti - (0.25 + 0.035 * n)) / 0.45
    if 0 < v < 1: T.put_sparkle(frame, tx + TT.adv + 6 * k, yc - 26 * k, 10 * k * np.sin(np.pi * v), np.sin(np.pi * v))
    return frame

def nom(frame, t, a, b, lab, name, x, y):
    """un nom incrusté : rôle en capitales fines, nom en gel nacré qui sort lettre par lettre."""
    if t < a or t > b: return frame
    H, W = frame.shape[:2]; k = min(W / 768, H / 576); ti, to = t - a, t - (b - 0.40)
    LL = humaniste(lab.upper(), 10 * k, 600, tracking=0.20)
    al = _ease((ti - 0.08) / 0.25) * (1 - _ease(to / 0.3))
    if al > 0: T.put(frame, LL, x - LL.pad, y - LL.y0, al)
    NN = gel(name, 22 * k, "nacre")
    _pop_word(frame, name, 22 * k, "nacre", x - NN.pad, y + (LL.y1 - LL.y0) + 4 * k - NN.y0, ti, to, t0=0.12, stagger=0.025)
    return frame

def carte(frame, t, a, b, tit, sub="", bg=None):
    """l'écran titre plein cadre : le ciel de Porkonia (ou, si bg est une image, cette image en verre dépoli bleuté), les
    rubans de lumière, le titre en gel bordeaux qui sort lettre par lettre, le sous-titre en lettres fines."""
    if t < a or t > b: return frame
    H, W = frame.shape[:2]; k = min(W / 768, H / 576); ti, to = t - a, t - (b - 0.45)
    if isinstance(bg, np.ndarray):
        f = cv2.GaussianBlur(cv2.resize(bg, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 5)
        f = cv2.resize(f, (W, H), interpolation=cv2.INTER_LINEAR).astype(F32) / 255
        base = f * 0.55 + np.array([0.55, 0.75, 1.0], F32) * 0.45                          # verre dépoli bleuté
    else:
        base = ciel(1.0 + 0.03 * ti).astype(F32) / 255
    base = base + rubans(t, W, H, reveal=_eout(ti / 0.8), force=0.8)
    al = _ease(ti / 0.25) * (1 - _ease(to / 0.45))
    out = (np.clip(base, 0, 1) * 255).astype(np.uint8)
    TT = gel(tit, 62 * k, "bordeaux")
    _pop_word(out, tit, 62 * k, "bordeaux", W / 2 - TT.adv / 2 - TT.pad, H * 0.40 - TT.y0, ti, to + 0.2, t0=0.15,
              sweep_at=(ti - 0.9) / 0.7)
    if sub:
        SS_ = humaniste(sub, 17 * k, 500, col=(0.05, 0.22, 0.55), tracking=0.28, ombre=None, lueur=0.9)
        a2 = _ease((ti - 0.6) / 0.35)
        T.put(out, SS_, W / 2 - SS_.adv / 2 - SS_.pad, H * 0.40 + (TT.y1 - TT.y0) + 26 * k - SS_.y0, a2)
    frame[:] = cv2.addWeighted(frame, 1 - al, out, al, 0)
    return frame

def generique(frame, t, a, b, tit, artistes, mention=""):
    """un générique discret (en bas à gauche) : les artistes en lettres claires, le titre en gel nacré qui sort lettre par
    lettre, une mention discrète ; ruban de lumière derrière, reflet, sortie inverse. Pour un clip, préférer titre_musique."""
    if t < a or t > b: return frame
    H, W = frame.shape[:2]; k = min(W / 768, H / 576); ti, to = t - a, t - (b - 0.60)
    x0 = 34 * k; yc = H - 150 * k
    R = 4 * k; ocx, ocy = x0 + R, yc
    tx = x0
    TT = gel(tit, 46 * k, "nacre")
    _ruban_titre(frame, ocx, tx + TT.adv, yc + 8 * k, 26 * k, ti, to, t)
    AA = humaniste(artistes, 16 * k, 600, tracking=0.04)
    al = _ease((ti - 0.15) / 0.35) * (1 - _ease((to - 0.15) / 0.30))
    if al > 0: T.put(frame, AA, tx - AA.pad + (1 - _eout((ti - 0.15) / 0.45)) * 20 * k, yc - 30 * k - (AA.y1 - AA.y0) - AA.y0, al)
    n = len(tit.replace(" ", "")); sw = (ti - (0.30 + 0.035 * n + 0.15)) / 0.70
    _pop_word(frame, tit, 46 * k, "nacre", tx - TT.pad, yc - 26 * k - TT.y0, ti, to, t0=0.25, sweep_at=sw)
    if mention:
        MM = humaniste(mention, 11 * k, 500, col=(0.94, 0.96, 1.0), tracking=0.08)
        a3 = _ease((ti - 0.9) / 0.4) * (1 - _ease(to / 0.3))
        if a3 > 0: T.put(frame, MM, tx - MM.pad, yc - 26 * k + (TT.y1 - TT.y0) + 10 * k - MM.y0, a3)
    v = (ti - (0.30 + 0.035 * n)) / 0.45
    if 0 < v < 1: T.put_sparkle(frame, tx + TT.adv + 6 * k, yc - 30 * k, 11 * k * np.sin(np.pi * v), np.sin(np.pi * v))
    return frame


# ------------------------------------------------------------------------------------------------ les bulles ------
_bulle = {}
def bulle(r):
    """une bulle de verre (rayon r px) : presque transparente, bord clair légèrement irisé, petit reflet net en haut à gauche."""
    r = int(max(r, 3))
    if r in _bulle: return _bulle[r]
    n = 2 * r + 6; c = n / 2; yy, xx = np.mgrid[0:n, 0:n].astype(F32); x, y = (xx - c) / r, (yy - c) / r; d = np.sqrt(x * x + y * y)
    inside = np.clip((1 - d) * r + 0.5, 0, 1)
    rim = np.clip(np.exp(-((d - 0.93) / 0.07) ** 2) * 0.75 + (d ** 6) * 0.25, 0, 1) * inside
    ang = np.arctan2(y, x)
    irid = np.dstack([0.75 + 0.25 * np.cos(ang * 2 + 0.0), 0.85 + 0.15 * np.cos(ang * 2 + 2.1), 1.0 + 0 * ang])
    hl = np.exp(-(((x + 0.38) / 0.20) ** 2 + ((y + 0.42) / 0.12) ** 2)) * 0.95
    low = np.exp(-(((x - 0.30) / 0.30) ** 2 + ((y - 0.55) / 0.10) ** 2)) * 0.35
    a = np.clip(inside * 0.08 + rim + hl + low, 0, 1)
    col = np.clip(irid * rim[..., None] + (hl + low)[..., None] + np.array([0.75, 0.90, 1.0], F32) * (inside * 0.08)[..., None], 0, None)
    col = col / np.maximum(a, 1e-4)[..., None]
    L = T.Layer(np.clip(col, 0, 1) * a[..., None], a); _bulle[r] = L
    return L

def bulles(frame, t, t0, t1, zone, n=7, seed=3):
    """quelques bulles qui montent doucement dans zone (x0, y0, x1, y1), de t0 à t1. Avec retenue : pas une nuée."""
    rng = np.random.default_rng(seed); x0, y0, x1, y1 = zone
    for i in range(n):
        r = rng.uniform(10, 34) * frame.shape[0] / 1080; px = rng.uniform(x0, x1); sp = rng.uniform(40, 90) * frame.shape[0] / 1080
        st = t0 + rng.uniform(0, 0.8); ph = rng.uniform(0, 6.3); life = rng.uniform(2.2, 3.6)
        u = (t - st) / life
        if not 0 < u < 1 or t > t1 + 0.4: continue
        a = _ease(u / 0.15) * (1 - _ease((u - 0.8) / 0.2)) * (1 - _ease((t - t1) / 0.4))
        x = px + 14 * np.sin((t - st) * 1.8 + ph); y = y1 - (t - st) * sp
        B = bulle(r); T.put(frame, B, x - B.w / 2, y - B.h / 2, a)

def titre_musique(frame, t, a, b, parties, artistes, mention="", style="pop"):
    """style="rock" : la version rock (voir _titre_rock) ; style="electro" : le mur de LED (voir _titre_electro). Sinon (« pop ») : le TITRE DE LA MUSIQUE, en grand au début d'un clip (Kenny, 18 déc. : « en gros », « que ça fasse Y2K ») :
    les mots en gel bonbon brillant cerclés de blanc comme des autocollants (parties : [("Casa", "aqua"), ("déraille",
    "rose")]), qui sortent lettre par lettre en rebondissant ; rubans de lumière derrière, quelques bulles, reflet qui passe,
    les artistes en capitales fines dessous, une mention discrète. L'image derrière s'assombrit à peine au centre."""
    if t < a or t > b: return frame
    if style == "casa":
        from casa_titre import titre as casa
        return casa(frame, t, a, b, parties, artistes, mention)
    if style == "rock": return _titre_rock(frame, t, a, b, parties, artistes, mention)
    if style == "electro": return _titre_electro(frame, t, a, b, parties, artistes, mention)
    H, W = frame.shape[:2]; k = min(W / 768, H / 576); ti, to = t - a, t - (b - 0.55)
    al = _ease(ti / 0.3) * (1 - _ease(to / 0.55))
    yy, xx = np.mgrid[0:H:4, 0:W:4].astype(F32)                                          # un voile très doux au centre (pas une boîte)
    v = np.exp(-(((xx - W / 2) / (0.48 * W)) ** 2 + ((yy - H * 0.47) / (0.30 * H)) ** 2)) * 0.30 * al
    v = cv2.resize(v, (W, H), interpolation=cv2.INTER_LINEAR)
    frame[:] = (frame.astype(F32) * (1 - v[..., None] * np.array([0.9, 0.8, 0.5], F32))).astype(np.uint8)
    lum = rubans(t, W, H, reveal=_eout((ti - 0.10) / 0.9), force=0.75 * (1 - _ease(to / 0.5)),
                 defs=[dict(P=[(-0.05, 0.62), (0.30, 0.30), (0.68, 0.78), (1.05, 0.36)], w=0.09, cols=((1.0, 1.0, 1.0), (0.45, 0.95, 1.0), (1.0, 0.65, 0.90)), ph=0.4),
                       dict(P=[(-0.05, 0.40), (0.35, 0.72), (0.65, 0.22), (1.05, 0.58)], w=0.06, cols=((0.80, 1.0, 1.0), (1.0, 0.80, 0.95), (0.60, 0.90, 1.0)), ph=2.0)])
    frame[:] = (np.clip(frame.astype(F32) / 255 + lum, 0, 1) * 255).astype(np.uint8)
    bulles(frame, t, a + 0.2, b - 0.5, (W * 0.12, H * 0.25, W * 0.88, H * 0.82))
    size = 84 * k; gap = 22 * k
    Ws = [gel(m_, size, te, blanc=0.055) for m_, te in parties]
    tot = sum(L.adv for L in Ws) + gap * (len(Ws) - 1); x = W / 2 - tot / 2; yb = H * 0.40
    n_all = sum(len(m_.replace(" ", "")) for m_, _ in parties); j0 = 0
    for (m_, te), L in zip(parties, Ws):
        sw = (ti - (0.25 + 0.05 * n_all + 0.10)) / 0.75
        _pop_word(frame, m_, size, te, x - L.pad, yb - L.y0, ti, to, t0=0.20 + 0.05 * j0, stagger=0.05, sweep_at=sw, blanc=0.055, dur=0.34)
        x += L.adv + gap; j0 += len(m_)
    AA = humaniste(artistes.upper(), 15 * k, 600, tracking=0.20)
    a2 = _ease((ti - 0.75) / 0.40) * (1 - _ease((to - 0.10) / 0.35))
    ytxt = yb + (Ws[0].y1 - Ws[0].y0) + 34 * k
    if a2 > 0: T.put(frame, AA, W / 2 - AA.adv / 2 - AA.pad, ytxt - AA.y0 + (1 - _eout((ti - 0.75) / 0.5)) * 12 * k, a2)
    if mention:
        MM = humaniste(mention, 10.5 * k, 500, col=(0.92, 0.95, 1.0), tracking=0.10)
        a3 = _ease((ti - 1.10) / 0.40) * (1 - _ease(to / 0.30))
        if a3 > 0: T.put(frame, MM, W / 2 - MM.adv / 2 - MM.pad, ytxt + (AA.y1 - AA.y0) + 16 * k - MM.y0, a3)
    for (fx, fy, t_) in ((0.5 - tot / W / 2 + 0.01, 0.40, 0.95), (0.5 + tot / W / 2 - 0.02, 0.38, 1.25)):   # deux éclats, pas plus
        u = (ti - t_) / 0.5
        if 0 < u < 1: T.put_sparkle(frame, fx * W, fy * H, 16 * k * np.sin(np.pi * u), np.sin(np.pi * u))
    return frame


# ------------------------------------------------------------------------------------------------ le chrome -------
# (18 déc. 2026, après le gel refusé pour « Canal Pork » : Kenny revient au cochon chrome, en gardant l'objectif et les nuages)
F_CHROME = {"rond": F_ROUND, "rubik": os.path.join(POL, "Rubik-BlackItalic.woff"),
            "russo": os.path.join(POL, "RussoOne-Regular.woff"), "audiowide": os.path.join(POL, "Audiowide-Regular.woff")}
CHROMES = {   # le ciel et le sol que reflète le métal : (position, couleur), du haut (ciel) au bas (sol)
    "argent": [(0.00, (0.08, 0.20, 0.55)), (0.30, (0.50, 0.74, 1.00)), (0.49, (0.98, 1.00, 1.00)), (0.52, (0.08, 0.07, 0.13)),
               (0.66, (0.40, 0.31, 0.30)), (1.00, (0.96, 0.90, 0.84))],
    "rose":   [(0.00, (0.35, 0.02, 0.30)), (0.30, (0.98, 0.45, 0.78)), (0.49, (1.00, 0.95, 0.98)), (0.52, (0.16, 0.02, 0.12)),
               (0.66, (0.62, 0.12, 0.38)), (1.00, (1.00, 0.78, 0.90))],
    "or":     [(0.00, (0.40, 0.20, 0.02)), (0.30, (0.95, 0.75, 0.30)), (0.49, (1.00, 0.98, 0.85)), (0.52, (0.22, 0.10, 0.02)),
               (0.66, (0.65, 0.40, 0.10)), (1.00, (1.00, 0.92, 0.65))],
    "noir":   [(0.00, (0.02, 0.02, 0.05)), (0.30, (0.30, 0.34, 0.45)), (0.49, (0.92, 0.94, 1.00)), (0.52, (0.01, 0.01, 0.02)),
               (0.66, (0.10, 0.08, 0.10)), (1.00, (0.45, 0.42, 0.48))],
}
CONTOURS = {"bleu": ((0.02, 0.06, 0.22), (0.45, 0.85, 1.0)), "rock": ((0.0, 0.0, 0.0), (1.0, 0.25, 0.65)),
            "bordeaux": ((0.20, 0.0, 0.05), (1.0, 0.85, 0.55))}

def _chrome_shade(mb, mf, ss, size, teinte, contour="bleu", lueur=0.55):
    h, w = mb.shape
    D = cv2.resize(ndi.distance_transform_edt(mb).astype(F32) / ss, (w // ss, h // ss), interpolation=cv2.INTER_AREA)
    m = cv2.resize(mb.astype(F32), (w // ss, h // ss), interpolation=cv2.INTER_AREA)
    rows = np.nonzero(cv2.resize(mf.astype(F32), (w // ss, h // ss), interpolation=cv2.INTER_AREA).max(1) > 0.3)[0]
    y0, y1 = int(rows[0]), int(rows[-1]); hh, ww = m.shape
    bev = max(size * 0.075, 2.0)
    hgt = np.clip(D / bev, 0, 1); pillow = (1 - (1 - hgt) ** 2.2) * bev * 1.1
    gy, gx = np.gradient(cv2.GaussianBlur(pillow, (0, 0), 0.5))
    n = np.dstack([-gx, -gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    v = np.clip((np.arange(hh, dtype=F32)[:, None] - y0) / max(y1 - y0, 1), 0, 1) * np.ones((1, ww), F32)
    e = np.clip(v * 0.92 + 0.04 + 0.55 * n[..., 1] + 0.12 * n[..., 0], 0, 1)          # ce que la surface reflète
    st = CHROMES[teinte]; P = np.array([p for p, _ in st], F32); C = np.array([c for _, c in st], F32)
    col = np.stack([np.interp(e, P, C[:, i]) for i in range(3)], -1).astype(F32)
    diff = np.clip(n @ LIGHT, 0, 1)
    col = col * (0.80 + 0.30 * diff[..., None]) + (np.clip(diff - 0.86, 0, 1) ** 1.3 * 5.0)[..., None]   # éclats sur le biseau
    lip = np.clip(1 - np.abs(D - bev * 0.95) / (bev * 0.22), 0, 1) * (n[..., 1] < 0.05) * 0.35          # fil de lumière à la cassure
    col = col + lip[..., None]
    dark, glow = (np.array(c, F32) for c in CONTOURS[contour])
    rgb = np.zeros((hh, ww, 3), F32); A = np.zeros((hh, ww), F32)
    ow = max(1.5, size * 0.045)
    Do = cv2.resize(ndi.distance_transform_edt(~mb).astype(F32) / ss, (ww, hh), interpolation=cv2.INTER_AREA)
    stroke = np.clip(ow - Do + 0.5, 0, 1)
    sh = np.clip(cv2.GaussianBlur(np.roll(np.roll(stroke, int(size * 0.07), 0), int(size * 0.04), 1), (0, 0), size * 0.06), 0, 1) * 0.5
    rgb, A = T.over(rgb, A, np.zeros(3, F32) * sh[..., None], sh)
    gl = np.clip(cv2.GaussianBlur(stroke, (0, 0), size * 0.12) * 1.1, 0, 1) * lueur
    rgb, A = T.over(rgb, A, glow * gl[..., None], gl)
    rgb, A = T.over(rgb, A, dark * stroke[..., None], stroke)
    rgb, A = T.over(rgb, A, np.clip(col, 0, 1) * m[..., None], m)
    L = T.Layer(rgb, A, m); L.y0, L.y1 = y0, y1
    return L

_chr = {}
def chrome(s, size, teinte="argent", police="rubik", tracking=0.0, only=None, contour="bleu", lueur=0.55):
    """des lettres en CHROME façon logo de l'an 2000 : le métal reflète un ciel bleu, une ligne d'horizon et un sol chaud ;
    biseau arrondi, éclats, fin trait sombre et lueur (cyan pour la chaîne, rose pour le rock). only=i : la lettre i seule.
    teinte : argent, rose, or, noir. police : rubik (Rubik Black Italic), rond, russo, audiowide."""
    key = (s, int(size), teinte, police, tracking, only, contour, lueur)
    if key in _chr: return _chr[key]
    ss = 3; font = ImageFont.truetype(F_CHROME[police], int(size * ss))
    d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    adv = [d0.textlength(c, font=font) + tracking * size * ss for c in s]
    pad = int(size * 0.55 * ss); w = int(sum(adv) + 2 * pad); h = int(size * 1.45 * ss + 2 * pad)
    big = Image.new("L", (w, h), 0); db = ImageDraw.Draw(big); full = Image.new("L", (w, h), 0); dfu = ImageDraw.Draw(full); x = pad
    for i, (c, a) in enumerate(zip(s, adv)):
        dfu.text((x, pad), c, font=font, fill=255)
        if only is None or i == only: db.text((x, pad), c, font=font, fill=255)
        x += a
    L = _chrome_shade(np.array(big) > 127, np.array(full) > 127, ss, size, teinte, contour, lueur)
    L.pad = pad // ss; L.adv = sum(adv) / ss
    _chr[key] = L
    return L


# ------------------------------------------------------------------------------------------------ le titre rock ---
F_MARKER = os.path.join(POL, "PermanentMarker-Regular.woff")

def _tourne(L, ang, sc=1.0):
    """un calque tourné (degrés) et mis à l'échelle autour de son centre (garde .fill)."""
    h, w = L.a.shape; n = int(max(w, h) * 1.2 * max(sc, 0.05)) + 4
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, sc); M[:, 2] += (n / 2 - w / 2, n / 2 - h / 2)
    f = lambda x: cv2.warpAffine(x, M, (n, n), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    return T.Layer(f(L.rgb), f(L.a), None if L.fill is None else f(L.fill))

_mk = {}
def marqueur(s, size, col=(1.0, 1.0, 1.0), contour=(0.0, 0.0, 0.0)):
    """du texte écrit au marqueur (Permanent Marker), cerné de noir : l'écriture à la main des pochettes pop-punk."""
    key = (s, int(size), col, contour)
    if key in _mk: return _mk[key]
    ss = 2; font = ImageFont.truetype(F_MARKER, int(size * ss)); d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    adv = d0.textlength(s, font=font); pad = int(size * 0.5 * ss); w = int(adv + 2 * pad); h = int(size * 1.6 * ss + 2 * pad)
    mf, ms = Image.new("L", (w, h), 0), Image.new("L", (w, h), 0); ow = max(2, int(size * 0.12 * ss))
    ImageDraw.Draw(mf).text((pad, pad), s, font=font, fill=255)
    ImageDraw.Draw(ms).text((pad, pad), s, font=font, fill=255, stroke_width=ow, stroke_fill=255)
    f = cv2.resize(np.array(mf).astype(F32) / 255, (w // ss, h // ss), interpolation=cv2.INTER_AREA)
    st = cv2.resize(np.array(ms).astype(F32) / 255, (w // ss, h // ss), interpolation=cv2.INTER_AREA)
    rgb = np.zeros(f.shape + (3,), F32); A = np.zeros(f.shape, F32)
    sh = np.clip(cv2.GaussianBlur(np.roll(np.roll(st, int(size * 0.08), 0), int(size * 0.06), 1), (0, 0), size * 0.05), 0, 1) * 0.5
    rgb, A = T.over(rgb, A, np.zeros(3, F32) * sh[..., None], sh)
    rgb, A = T.over(rgb, A, np.array(contour, F32) * st[..., None], st)
    rgb, A = T.over(rgb, A, np.array(col, F32) * f[..., None], f)
    rows = np.nonzero(f.max(1) > 0.3)[0]
    L = T.Layer(rgb, A, f); L.pad = pad // ss; L.adv = adv / ss; L.y0, L.y1 = int(rows[0]), int(rows[-1])
    _mk[key] = L
    return L

def _trait(frame, pts, u, ep, col, seed=0, alpha=1.0):
    """un trait de marqueur tracé à la main (pts : la ligne ; u de 0 à 1 : la part déjà tracée), un peu tremblé."""
    if u <= 0 or alpha <= 0: return
    pts = np.array(pts, F32); seg = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    n = max(int(seg[-1] / 3), 2); s_ = np.linspace(0, seg[-1] * min(u, 1), n)
    xs, ys = np.interp(s_, seg, pts[:, 0]), np.interp(s_, seg, pts[:, 1])
    rng = np.random.default_rng(seed); ys = ys + np.convolve(rng.normal(0, 1.4, n), np.ones(9) / 9, mode="same")
    H, W = frame.shape[:2]; m = np.zeros((H, W), np.uint8)
    P = np.stack([xs, ys], 1).astype(np.int32)
    cv2.polylines(m, [P], False, 255, int(ep * 1.5) + 4, cv2.LINE_AA)
    cv2.polylines(m, [P], False, 128, int(ep), cv2.LINE_AA)
    out = m.astype(F32)
    edge = np.clip(cv2.GaussianBlur((out > 0).astype(F32), (0, 0), 0.8) * 1.4, 0, 1)
    fill = np.clip(cv2.GaussianBlur(((out > 0) & (out < 200)).astype(F32), (0, 0), 0.7) * 1.3, 0, 1)
    f = frame.astype(F32) / 255
    edge, fill = edge * alpha, fill * alpha
    f = f * (1 - edge[..., None])                                                          # le cerne noir
    f = f * (1 - fill[..., None]) + np.array(col, F32) * fill[..., None]
    frame[:] = (np.clip(f, 0, 1) * 255).astype(np.uint8)

def _etoile_marqueur(frame, cx, cy, R, ang, u, col, alpha=1.0):
    """une étoile à cinq branches griffonnée au marqueur."""
    if u <= 0 or alpha <= 0 or R < 2: return
    pts = [(cx + R * (1.0 if i % 2 == 0 else 0.42) * np.sin(ang + i * np.pi / 5), cy - R * (1.0 if i % 2 == 0 else 0.42) * np.cos(ang + i * np.pi / 5)) for i in range(11)]
    _trait(frame, pts, u, max(R * 0.16, 3), col, seed=int(cx), alpha=alpha)

def _titre_rock(frame, t, a, b, parties, artistes, mention=""):
    """le titre de la musique, version ROCK (Kenny, 18 déc. 2026 : le style bonbon « ne fait pas du tout rock ») : les mots
    en CHROME (argent, rose) cerné de noir et de néon rose, qui s'écrasent à l'écran l'un après l'autre, l'image tremble ;
    un trait de marqueur rose se trace dessous, deux étoiles griffonnées, les artistes écrits au marqueur ; le titre est
    légèrement penché. Le même titre, la même place que la version pop, juste plus brut."""
    H, W = frame.shape[:2]; k = min(W / 768, H / 576); ti, to = t - a, t - (b - 0.45)
    al = _ease(ti / 0.2) * (1 - _ease(to / 0.45))
    slams = [0.15 + 0.28 * i for i in range(len(parties))]
    sh = sum(np.exp(-(ti - s0) / 0.07) * (ti > s0) for s0 in slams)                            # l'image tremble à chaque impact
    if sh > 0.02:
        rng = np.random.default_rng(int(t * 50)); dx, dy = rng.normal(0, 11 * sh, 2)
        frame[:] = cv2.warpAffine(frame, np.float32([[1.02, 0, dx - W * 0.01], [0, 1.02, dy - H * 0.01]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    yy, xx = np.mgrid[0:H:4, 0:W:4].astype(F32)                                              # l'image s'assombrit autour du titre
    v = np.exp(-(((xx - W / 2) / (0.55 * W)) ** 2 + ((yy - H * 0.45) / (0.32 * H)) ** 2)) * 0.42 * al
    v = cv2.resize(v, (W, H), interpolation=cv2.INTER_LINEAR)
    frame[:] = (frame.astype(F32) * (1 - v[..., None])).astype(np.uint8)
    size = 92 * k; gap = 26 * k; ang = 4.0
    Ws = [chrome(m_, size, te, contour="rock", lueur=0.65) for m_, te in parties]
    tot = sum(L.adv for L in Ws) + gap * (len(Ws) - 1); x = W / 2 - tot / 2; yb = H * 0.40
    tilt = np.tan(np.radians(ang))
    for i, ((m_, te), L) in enumerate(zip(parties, Ws)):
        u = (ti - slams[i]) / 0.13
        if u > 0:
            sc = (1 + 1.3 * (1 - (1 - (1 - _cl(u)) ** 2))) * (1 - 0.6 * _ease(to / 0.3))
            gl = reflet(L, (ti - (slams[-1] + 0.45 + 0.12 * i)) / 0.6, largeur=0.22, force=0.9)
            LL = _tourne(T.Layer(np.clip(L.rgb + (0 if gl is None else gl[..., None]), 0, 1) * (L.a[..., None] > 0), L.a, L.fill), ang, sc)
            cx = x + L.adv / 2; cy = yb + (L.y0 + L.y1) / 2 - L.y0 - (cx - W / 2) * tilt
            T.put(frame, LL, cx - LL.w / 2, cy - LL.h / 2, _cl(u * 2) * (1 - _ease(to / 0.3)))
            if 0 < ti - slams[i] < 0.30:                                                        # éclair blanc à l'impact
                e = 1 - (ti - slams[i]) / 0.30; T.put_sparkle(frame, cx + L.adv * 0.35, cy - (L.y1 - L.y0) * 0.55, 34 * k * e, e)
        x += L.adv + gap
    yline = yb + (Ws[0].y1 - Ws[0].y0) + 18 * k                                               # le trait de marqueur rose
    x0, x1 = W / 2 - tot / 2 + 10 * k, W / 2 + tot / 2
    pts = [(x0 + (x1 - x0) * s_, yline - (x0 + (x1 - x0) * s_ - W / 2) * tilt + 5 * k * np.sin(s_ * 9)) for s_ in np.linspace(0, 1, 40)]
    fin = 1 - _ease(to / 0.30)
    _trait(frame, pts, 1 - (1 - _cl((ti - (slams[-1] + 0.20)) / 0.35)) ** 3, 7 * k, (1.0, 0.20, 0.60), seed=4, alpha=fin)
    for (fx, fy, t_, R) in ((x0 - 34 * k, yb - 6 * k, 0.95, 20 * k), (x1 + 30 * k, yb + 6 * k - tot * tilt * 0.5, 1.15, 15 * k)):
        _etoile_marqueur(frame, fx, fy, R, -0.2, 1 - (1 - _cl((ti - t_) / 0.30)) ** 3, (1.0, 0.92, 0.25), alpha=fin)
    AA = marqueur(artistes, 21 * k)
    a2 = _ease((ti - 0.85) / 0.25) * (1 - _ease((to - 0.05) / 0.3))
    if a2 > 0:
        LL = _tourne(AA, ang * 0.6); T.put(frame, LL, W / 2 - LL.w / 2, yline + 22 * k - LL.h / 2 + AA.pad + (AA.y1 - AA.y0) / 2, a2)
    if mention:
        MM = humaniste(mention, 10.5 * k, 500, col=(0.92, 0.95, 1.0), tracking=0.10)
        a3 = _ease((ti - 1.20) / 0.40) * (1 - _ease(to / 0.30))
        if a3 > 0: T.put(frame, MM, W / 2 - MM.adv / 2 - MM.pad, yline + 64 * k - MM.y0, a3)
    return frame


# ------------------------------------------------------------------------------------------------ le titre électro -
# (18 déc. 2026, « Minuit filtré » de DJ Fat Bass, clip façon Alive 2007 : le titre s'allume sur un mur de LED, comme
# la pyramide ; il « s'ouvre » de bas en haut comme un filtre qu'on ouvre)
_ledc = {}
def _led_grid(s, rows, police="russo"):
    """le texte tramé en points de LED : (grille 0-1 de rows lignes, nombre de colonnes)."""
    key = (s, rows, police)
    if key not in _ledc:
        ss = 8; font = ImageFont.truetype(F_CHROME[police], int(rows * ss * 1.25))
        d0 = ImageDraw.Draw(Image.new("L", (1, 1))); w = int(d0.textlength(s, font=font)) + 4 * ss
        im = Image.new("L", (w, int(rows * ss * 2.2)), 0); ImageDraw.Draw(im).text((2 * ss, 0), s, font=font, fill=255)
        a = np.array(im); ys = np.nonzero(a.max(1) > 0)[0]; a = a[ys[0]:ys[-1] + 1]
        g = cv2.resize(a.astype(F32) / 255, (max(int(round(a.shape[1] / a.shape[0] * rows)), 1), rows), interpolation=cv2.INTER_AREA)
        _ledc[key] = np.clip((g - 0.28) / 0.35, 0, 1)
    return _ledc[key]

_dot = {}
def _dot_tile(c):
    if c not in _dot:
        yy, xx = np.mgrid[0:c, 0:c].astype(F32) + 0.5; r = np.hypot(xx - c / 2, yy - c / 2) / (c * 0.40)
        _dot[c] = np.clip(1.15 - r ** 3, 0, 1)
    return _dot[c]

def led(frame, grid, x0, y0, c, col_fn, alpha=1.0, glow=0.9):
    """pose une grille de LED (intensités 0-1) : un point rond par case de c px, sa couleur donnée par col_fn(lignes,
    colonnes) -> (r, g, b) par case, et le halo des LED allumées. Seules les LED allumées se voient (pas de panneau,
    pas de boîte derrière le texte). En place sur frame (RGB uint8)."""
    P = 6; R0, C0 = grid.shape
    grid = np.pad(grid, P); R, C = grid.shape; H, W = frame.shape[:2]
    x0, y0 = int(x0) - P * c, int(y0) - P * c; x1, y1 = x0 + C * c, y0 + R * c
    if x1 <= 0 or y1 <= 0 or x0 >= W or y0 >= H or alpha <= 0 or grid.max() <= 0: return frame
    rr, cc = np.mgrid[0:R, 0:C]; col = col_fn(rr - P, cc - P) * grid[..., None]
    big = cv2.resize(col.astype(F32), (C * c, R * c), interpolation=cv2.INTER_NEAREST)
    gb = cv2.resize(grid.astype(F32), (C * c, R * c), interpolation=cv2.INTER_NEAREST)
    dot = np.tile(_dot_tile(c), (R, C))
    lit = big * dot[..., None]
    small = cv2.resize(big, ((C * c) // 4 + 1, (R * c) // 4 + 1), interpolation=cv2.INTER_AREA)
    g = cv2.resize(cv2.GaussianBlur(small, (0, 0), c * 0.55), (C * c, R * c), interpolation=cv2.INTER_LINEAR) * glow
    dark = np.clip(gb * dot, 0, 1)[..., None] * 0.6                                       # l'image s'efface sous les LED allumées seulement
    X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
    sl = (slice(Y0 - y0, Y1 - y0), slice(X0 - x0, X1 - x0))
    sub = frame[Y0:Y1, X0:X1].astype(F32) / 255
    sub = sub * (1 - alpha * dark[sl]) + alpha * (lit[sl] * 1.25 + g[sl] * 0.55)
    frame[Y0:Y1, X0:X1] = (np.clip(sub, 0, 1) * 255).astype(np.uint8)
    return frame

def _titre_electro(frame, t, a, b, parties, artistes, mention=""):
    """le titre de la musique, version ÉLECTRO (Alive 2007) : il s'allume sur un mur de LED. Les lignes s'ouvrent de bas en
    haut comme un filtre passe-bas qu'on ouvre (« filtré »), les couleurs défilent en diagonale (rouge, blanc, puis rouge),
    les artistes s'allument en LED blanches dessous ; extinction par colonnes, au hasard."""
    H, W = frame.shape[:2]; k = min(W / 768, H / 576); ti, to = t - a, t - (b - 0.6)
    yy, xx = np.mgrid[0:H:4, 0:W:4].astype(F32)                                              # la salle s'assombrit autour
    v = np.exp(-(((xx - W / 2) / (0.6 * W)) ** 2 + ((yy - H * 0.45) / (0.32 * H)) ** 2)) * 0.5 * _ease(ti / 0.3) * (1 - _ease(to / 0.6))
    frame[:] = (frame.astype(F32) * (1 - cv2.resize(v, (W, H), interpolation=cv2.INTER_LINEAR)[..., None])).astype(np.uint8)
    txt = " ".join(m_ for m_, _ in parties).upper()
    G = _led_grid(txt, 15); R, C = G.shape; c = int(min(10 * k, (W * 0.86) / C)); c = max(c, 6)
    x0 = W / 2 - C * c / 2; y0 = H * 0.40 - R * c / 2
    op = _ease((ti - 0.15) / 1.1)                                                            # le filtre qui s'ouvre, de bas en haut
    rows = np.arange(R)[:, None]; reveal = np.clip((op * (R + 6) - (R - 1 - rows)) / 6, 0, 1)
    rng = np.random.default_rng(3); colk = rng.random(C)                                     # l'extinction, colonne par colonne
    off = np.clip((to * 1.6 - colk[None, :] * 0.8) / 0.2, 0, 1) if to > 0 else 0
    flick = 0.85 + 0.15 * np.sin(t * 47 + np.arange(C)[None, :] * 0.9)
    grid = G * reveal * (1 - off) * flick
    def col(r_, c_):
        ph = (c_ * 0.06 + r_ * 0.10 - t * 1.6) % 3.0
        red = np.stack([np.ones_like(ph, dtype=F32), np.full_like(ph, 0.10, dtype=F32), np.full_like(ph, 0.16, dtype=F32)], -1)
        wht = np.stack([np.ones_like(ph, dtype=F32), np.full_like(ph, 0.92, dtype=F32), np.full_like(ph, 0.95, dtype=F32)], -1)
        m = np.clip(1 - np.abs(ph - 1.5) / 0.5, 0, 1)[..., None]
        return red * (1 - m) + wht * m
    led(frame, grid, x0, y0, c, col, alpha=1.0)
    G2 = _led_grid(artistes.upper(), 7); R2, C2 = G2.shape; c2 = max(int(c * 0.62), 4)
    a2 = _cl((ti - 1.0) / 0.5); m2 = (np.arange(C2)[None, :] < a2 * C2 * 1.05)            # les artistes défilent de gauche à droite
    off2 = np.clip((to * 1.6 - rng.random(C2)[None, :] * 0.8) / 0.2, 0, 1) if to > 0 else 0
    led(frame, G2 * m2 * (1 - off2), W / 2 - C2 * c2 / 2, y0 + R * c + 3.2 * c, c2,
        lambda r_, c_: np.broadcast_to(np.array([0.95, 0.97, 1.0], F32), r_.shape + (3,)), alpha=1.0, glow=0.6)
    if mention:
        MM = humaniste(mention, 10.5 * k, 500, col=(0.92, 0.95, 1.0), tracking=0.10)
        a3 = _ease((ti - 1.6) / 0.4) * (1 - _ease(to / 0.3))
        if a3 > 0: T.put(frame, MM, W / 2 - MM.adv / 2 - MM.pad, y0 + R * c + 3.2 * c + R2 * c2 + 2.5 * c, a3)
    return frame

