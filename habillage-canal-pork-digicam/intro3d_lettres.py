"""Les lettres 3D de l'intro « Canal Pork 2004 » : une carte de distances signées (SDF) par lettre de « Canal » et « Pork »,
dans la police des titrages Y2K (M PLUS Rounded Black). Unité : 1 = hauteur des capitales.
    python3 intro3d_lettres.py DOSSIER      → lettres_2004.bin (float32) et lettres_2004.h (dimensions, positions dans le mot,
                                              avance), lus par moteur-3d/p3d/intro2004.c ; intro3d_rendu.py le fait tout seul
    layout()                                → où sont les lettres dans leur mot (y2k_intro.py y pose les éclats)
"""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "polices", "MPLUSRounded1c-Black.ttf")
SIZE = 640                                  # taille de rendu de la police (px)
PPU = 150.0                                 # pixels de texture par unité (hauteur des capitales = 1)
WORDS = ("Canal", "Pork")
f = ImageFont.truetype(FONT, SIZE)
capbox = f.getbbox("H"); cap_px = capbox[3] - capbox[1]; base_y = capbox[3]   # ligne de base (en px depuis le haut du dessin)


def layout():
    """les 9 lettres dans leur mot, en unités : (mot, lettre, gauche, droite, haut), le mot commençant en x = 0, ligne de base
    en y = 0 ; et l'avance de chaque mot."""
    out = []
    for word in WORDS:
        for i, c in enumerate(word):
            pen = f.getlength(word[:i]); bb = f.getbbox(c)
            out.append((word, c, (pen + bb[0]) / cap_px, (pen + bb[2]) / cap_px, (base_y - bb[1]) / cap_px))
    return out, {w: f.getlength(w) / cap_px for w in WORDS}


def bake(out_dir):
    from scipy import ndimage as ndi
    k = PPU / cap_px                                                            # px de police -> px de texture
    letters, blob = [], []
    for word in WORDS:
        for i, c in enumerate(word):
            pen = f.getlength(word[:i]); bb = f.getbbox(c)                       # position de la lettre dans le mot (avec l'approche)
            m = int(0.32 * cap_px)                                              # marge autour de la lettre
            w, h = bb[2] - bb[0] + 2 * m, bb[3] - bb[1] + 2 * m
            im = Image.new("L", (w, h), 0); ImageDraw.Draw(im).text((m - bb[0], m - bb[1]), c, font=f, fill=255)
            a = np.array(im) > 127
            sdf = ((ndi.distance_transform_edt(~a) - ndi.distance_transform_edt(a)) / cap_px).astype(np.float32)   # en unités
            tw, th = max(int(w * k), 8), max(int(h * k), 8)
            sdf = np.array(Image.fromarray(sdf).resize((tw, th), Image.BILINEAR), np.float32)
            letters.append(dict(word=word, c=c, w=tw, h=th, x0=(pen + bb[0] - m) / cap_px, y1=(base_y - (bb[1] - m)) / cap_px,
                                sx=(w / cap_px) / tw, sy=(h / cap_px) / th, off=sum(x.size for x in blob)))
            blob.append(sdf)
    adv = layout()[1]
    np.concatenate([b.ravel() for b in blob]).astype(np.float32).tofile(os.path.join(out_dir, "lettres_2004.bin"))
    with open(os.path.join(out_dir, "lettres_2004.h"), "w") as fh:
        fh.write("// généré par habillage-canal-pork-digicam/intro3d_lettres.py : les 9 lettres de « Canal » et « Pork »\n")
        fh.write(f"#define NL 9\n#define LBIN_FLOATS {sum(b.size for b in blob)}\n")
        fh.write(f"static const float ADV_CANAL = {adv['Canal']:.4f}f, ADV_PORK = {adv['Pork']:.4f}f;\n")
        fh.write("typedef struct { int word, w, h, off; float x0, y1, sx, sy; } Lettre;      // word 0 : Canal, 1 : Pork ; x0, y1 : coin haut "
                 "gauche (unités, depuis le début du mot, ligne de base y = 0)\n")
        fh.write("static const Lettre LET[NL] = {\n")
        for L in letters:
            fh.write(f"    {{{WORDS.index(L['word'])}, {L['w']}, {L['h']}, {L['off']}, {L['x0']:.4f}f, {L['y1']:.4f}f, {L['sx']:.6f}f, "
                     f"{L['sy']:.6f}f}},   // {L['c']}\n")
        fh.write("};\n")
    print("ok", len(letters), "lettres", {w: round(v, 3) for w, v in adv.items()}, sum(b.size for b in blob) * 4 // 1024, "Ko")


if __name__ == "__main__":
    bake(sys.argv[1] if len(sys.argv) > 1 else ".")
