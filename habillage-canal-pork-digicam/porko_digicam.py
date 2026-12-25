"""Porko Digicam : l'effet « appareil photo numérique de poche, 2004 » du rendu Canal Pork digicam.
C'est le pendant du Porko Effect v3 (le magnétoscope) : on ne pose pas un filtre, on refait le trajet de l'image dans un
compact numérique de l'époque (capteur CCD 1/2,5", mode vidéo VGA en Motion-JPEG), dans l'ordre où ça arrive pour de vrai :

  objectif      petit grand-angle de compact : léger barillet, vignetage, aberration chromatique latérale ;
  capteur CCD   peu de latitude : les blancs crament d'un coup (et un ciel qui crame vire au cyan, car le rouge sature en dernier),
                « smear » : une source de lumière trop forte laisse une traînée verticale MAGENTA sur toute la hauteur de l'image,
                « purple fringing » : liseré violet autour des hautes lumières sur fond sombre (contre-jour, branches, lampes),
                bruit : grain fin + taches de couleur (chroma) qui grouillent dans les noirs dès que la lumière baisse,
                obturation lente la nuit : l'image d'avant traîne derrière ;
  traitement    couleurs « vives » sursaturées, courbe en S, netteté poussée (halos blancs autour des contours),
                réduction de bruit qui lisse les visages la nuit (effet aquarelle), balance des blancs automatique qui rate
                (orange sous les ampoules, vert-jaune sous les néons), exposition et autofocus qui se recalent à chaque coupe ;
  zoom numérique au-delà du zoom optique, l'appareil recadre et agrandit : l'image devient molle et pavée ;
  compression   Motion-JPEG : chaque image est un JPEG (blocs 8 x 8, moustiques autour des contours, aplats en escalier,
                couleur 4:2:0) ; on passe vraiment par un codage JPEG ;
  cadence       30 i/s le jour, 15 i/s la nuit (l'appareil allonge la pose) : l'image saccade, image tenue jusqu'à la suivante.

La date orange (data imprint) se grave AVANT la compression (digicam_ui.date_stamp), comme sur les photos de l'époque.
L'écran de l'appareil (REC, batterie, AF...) et les habillages de la chaîne se posent APRÈS, nets (digicam_ui, y2k_titles).

Utilisation :
    cam = Digicam("jour")                     # préréglages : jour, nuit, interieur, neon, flash, soir
    cam.cut()                                 # à chaque coupe : l'expo et l'autofocus se recalent
    out = cam(img_rgb, t)                     # t en secondes ; renvoie l'image traitée en 1440 x 1080 (out_wh)
    cam(img, t, dz=2.5)                       # zoom numérique x2,5 (au-delà de x1 : recadre et pavé)
    cam(img, t, date="'04 12 17")             # gravure de la date orange dans l'image (avant compression)
    flash_photo(img)                          # le rendu « photo au flash de soirée » (sur l'image propre, avant Digicam("flash"))
Les réglages d'un préréglage se changent à l'appel : Digicam("nuit", fps=12, q=40).
"""
import numpy as np, cv2

F32 = np.float32
SENSOR = (640, 480)                 # VGA, le mode vidéo des bons compacts de 2004 (QVGA 320 x 240 : Digicam(res=(320, 240)))

PRESETS = {
    #            gain : bruit (0 plein jour, 1 nuit à ISO 400) ; wb : balance des blancs ratée (R, V, B) ; fps : cadence du capteur
    "jour":      dict(gain=0.00, wb=(1.00, 1.00, 1.04), sat=1.28, con=1.12, expo=1.06, q=64, fps=30, fringe=0.55, smear=0.7, ghost=0.00, nr=0.0, sharp=1.05),
    "soir":      dict(gain=0.45, wb=(1.10, 1.00, 0.90), sat=1.15, con=1.10, expo=1.10, q=56, fps=25, fringe=0.65, smear=0.9, ghost=0.15, nr=0.3, sharp=0.95),
    "nuit":      dict(gain=1.00, wb=(1.12, 1.03, 0.84), sat=1.00, con=1.08, expo=1.18, q=48, fps=15, fringe=0.75, smear=1.0, ghost=0.32, nr=0.7, sharp=0.85),
    "interieur": dict(gain=0.65, wb=(1.22, 1.02, 0.74), sat=1.10, con=1.08, expo=1.12, q=54, fps=20, fringe=0.55, smear=0.8, ghost=0.18, nr=0.5, sharp=0.9),
    "neon":      dict(gain=0.75, wb=(0.92, 1.10, 0.88), sat=1.05, con=1.10, expo=1.12, q=52, fps=15, fringe=0.65, smear=0.9, ghost=0.25, nr=0.6, sharp=0.9),
    "flash":     dict(gain=0.20, wb=(0.98, 1.00, 1.06), sat=1.12, con=1.14, expo=0.95, q=70, fps=30, fringe=0.45, smear=0.0, ghost=0.00, nr=0.2, sharp=1.10),
}


def auto_preset(img):
    """jour / soir / nuit d'après la luminosité moyenne de l'image propre."""
    L = float(cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).mean()) / 255
    return "jour" if L > 0.38 else ("soir" if L > 0.24 else "nuit")


_BANKS = {}
def _bank(res):
    """les tirages de bruit et les cartes de l'objectif, communs à tous les appareils de même définition (mémoire)."""
    if res in _BANKS: return _BANKS[res]
    w, h = res; rng = np.random.default_rng(2004)
    # bruit : 16 tirages de grain fin et de taches de couleur (la chroma du capteur est en basse définition)
    nl = [cv2.GaussianBlur(rng.standard_normal((h, w)).astype(F32), (0, 0), 0.55) * 1.7 for _ in range(16)]
    nc = [cv2.resize(cv2.GaussianBlur(rng.standard_normal((h // 4, w // 4, 2)).astype(F32), (0, 0), 0.9) * 2.4, (w, h), interpolation=cv2.INTER_CUBIC) for _ in range(16)]
    fpn = (rng.standard_normal(w).astype(F32) * 0.6)[None, :]                                # bruit fixe en colonnes (capteur poussé)
    yy, xx = np.mgrid[0:h, 0:w].astype(F32)
    nx, ny = (xx - w / 2) / (w / 2), (yy - h / 2) / (w / 2)                                 # rayon normalisé (largeur)
    r2 = nx * nx + ny * ny
    vig = (1 - 0.30 * r2 * (1 - 0.18 * r2)).astype(F32)[..., None]                          # vignetage de compact, bien présent dans les coins
    k1 = 0.035                                                                               # léger barillet du grand-angle : le centre est un peu
    sc = (1 + k1 * r2) / (1 + k1 * (1 + (h / w) ** 2))                                       # grossi, les coins retombent exactement sur les coins
    mx = (w / 2 + nx * sc * (w / 2)).astype(F32); my = (h / 2 + ny * sc * (w / 2)).astype(F32)
    kc = 0.006                                                                               # aberration chromatique latérale : R plus grand, B plus petit
    mr = cv2.getRotationMatrix2D((w / 2, h / 2), 0, 1 + kc).astype(F32); mb = cv2.getRotationMatrix2D((w / 2, h / 2), 0, 1 - kc).astype(F32)
    _BANKS[res] = (nl, nc, fpn, vig, mx, my, mr, mb)
    return _BANKS[res]


class Digicam:
    def __init__(self, preset="jour", res=SENSOR, out_wh=(1440, 1080), seed=2004, **over):
        self.res, self.out_wh = res, out_wh
        self.p = dict(PRESETS[preset]); self.p.update(over); self.preset = preset
        w, h = res; self.w, self.h = w, h
        self.nl, self.nc, self.fpn, self.vig, self.mx, self.my, self.mr, self.mb = _bank(res)   # partagés entre tous les appareils
        self.n = seed % 16
        self.t_cut = -99.0; self.last_cap = None; self.cap_idx = None; self.prev = None
        self.ae_kick, self.af_kick = 0.22, 1.0

    def cut(self, ae=None, af=None):
        """une coupe : l'exposition sur-réagit puis se cale, l'autofocus pompe une fois (comme un nouveau plan filmé)."""
        self.t_cut = None; self.prev = None; self.cap_idx = None
        if ae is not None: self.ae_kick = ae
        if af is not None: self.af_kick = af

    # ------------------------------------------------------------------------------------------------------------
    def sensor(self, img, lt, dz=1.0, date=None, expo_mul=1.0, wb_mul=(1, 1, 1)):
        """le trajet complet d'une image capturée (résolution capteur), sans la mise à l'échelle finale."""
        p, w, h = self.p, self.w, self.h
        if img.shape[1] != w or img.shape[0] != h:
            img = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
        # --- objectif : barillet + aberration chromatique (sur l'image en entier, avant le capteur)
        img = cv2.remap(img, self.mx, self.my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        f = img.astype(F32) * (1 / 255)
        f = f * f                                                                            # en lumière linéaire (gamma 2)
        f[..., 0] = cv2.warpAffine(f[..., 0], self.mr, (w, h), borderMode=cv2.BORDER_REFLECT)
        f[..., 2] = cv2.warpAffine(f[..., 2], self.mb, (w, h), borderMode=cv2.BORDER_REFLECT)
        f *= self.vig
        # --- exposition auto (sur-réaction à la coupe) et balance des blancs (qui rate)
        ae = 1 + self.ae_kick * np.exp(-lt / 0.16) * np.cos(lt * 9)
        g = p["gain"]
        f *= F32(p["expo"] * ae * expo_mul * (1 + 0.55 * g))                                 # la nuit, le gain remonte un peu tout
        f *= np.array(p["wb"], F32) * np.array(wb_mul, F32)
        # --- capteur : smear vertical magenta sur les sources trop fortes (avant l'écrêtage)
        if p["smear"] > 0:                                                                   # seulement les PETITES sources très vives (lampadaire,
            hot = (f.min(2) > 1.5).astype(F32)                                               # phare, ampoule) : une colonne prise dans un grand
            col = hot.mean(0)                                                                # aplat clair (ciel, contre-jour) ne traîne pas
            col = np.where(col > 0.06, 0, col)
            if col.max() > 0.002:
                col = cv2.GaussianBlur(col[None, :], (0, 0), 0.7)[0]
                s = np.clip(col * 6.0, 0, 0.32) * F32(p["smear"])
                f += s[None, :, None] * np.array([0.80, 0.48, 0.92], F32)
        # --- bruit du capteur (proportionnel au gain, plus fort dans les noirs)
        i = self.n % 16; self.n += 1
        Y = f[..., 0] * 0.3 + f[..., 1] * 0.59 + f[..., 2] * 0.11
        sig = F32(0.004 + 0.030 * g) * (1.0 + 1.8 * np.clip(0.35 - Y, 0, 0.35))
        f += (self.nl[i] * sig)[..., None]
        a = F32(0.003 + 0.040 * g) * (0.4 + 1.6 * np.clip(0.4 - Y, 0, 0.4))
        f[..., 0] += self.nc[i][..., 0] * a; f[..., 2] += self.nc[i][..., 1] * a; f[..., 1] -= (self.nc[i][..., 0] + self.nc[i][..., 1]) * a * 0.35
        if g > 0.5: f += (self.fpn * F32(0.010 * g))[..., None]
        # --- retour en gamma, écrêtage DUR du numérique (un ciel qui crame vire au cyan : le rouge sature en dernier)
        f = np.sqrt(np.clip(f, 0, None))
        f = np.minimum(f, 1.0)
        # --- purple fringing : liseré violet autour des hautes lumières sur fond sombre
        if p["fringe"] > 0:
            Y = f[..., 0] * 0.3 + f[..., 1] * 0.59 + f[..., 2] * 0.11
            hi = np.clip((Y - 0.86) / 0.12, 0, 1)
            halo = np.clip(cv2.GaussianBlur(hi, (0, 0), 2.2) * 1.8 - hi * 1.5, 0, 1) * np.clip(1.15 - Y * 1.2, 0, 1)
            f += (halo * F32(0.55 * p["fringe"]))[..., None] * np.array([0.55, -0.35, 1.0], F32)
        # --- traitement : réduction de bruit (aquarelle), couleurs vives, courbe en S
        if p["nr"] > 0:
            sm = cv2.bilateralFilter(f, 5, 0.10, 3)
            f = cv2.addWeighted(f, 1 - 0.75 * p["nr"], sm, 0.75 * p["nr"], 0)
        Y = f[..., 0] * 0.3 + f[..., 1] * 0.59 + f[..., 2] * 0.11
        f = Y[..., None] + (f - Y[..., None]) * F32(p["sat"])
        f = f - F32(0.5)
        f = F32(0.5) + f * F32(p["con"]) * (1 - 0.35 * np.abs(f))                            # S : contraste au milieu, épaules douces
        if g > 0.3: f -= F32(0.025 * g)                                                      # noirs bouchés la nuit
        # --- l'image d'avant traîne (obturation lente)
        if p["ghost"] > 0 and self.prev is not None:
            f = cv2.addWeighted(f, 1 - p["ghost"], self.prev, p["ghost"], 0)
        self.prev = f
        # --- autofocus qui pompe à la coupe : flou, puis net, avec un petit dépassement
        afs = self.af_kick * (2.4 * np.exp(-lt / 0.10) * max(0.0, np.cos(lt * 11)) + 0.9 * np.exp(-((lt - 0.30) / 0.07) ** 2))
        if afs > 0.15: f = cv2.GaussianBlur(f, (0, 0), float(afs))
        # --- netteté poussée : halos blancs autour des contours
        f = cv2.addWeighted(f, 1 + p["sharp"], cv2.GaussianBlur(f, (0, 0), 1.0), -p["sharp"], 0)
        u8 = np.clip(f * 255, 0, 255).astype(np.uint8)
        # --- zoom numérique : recadrage + agrandissement (mou, pavé)
        if dz > 1.001:
            cw, ch = int(round(w / dz)), int(round(h / dz)); x0, y0 = (w - cw) // 2, (h - ch) // 2
            small = u8[y0:y0 + ch, x0:x0 + cw]
            u8 = cv2.addWeighted(cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR), 0.55,
                                 cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST), 0.45, 0)
        if date:
            from digicam_ui import date_stamp
            date_stamp(u8, date)
        # --- Motion-JPEG : chaque image est un JPEG (4:2:0) ; à la coupe le débit s'effondre un instant
        q = int(p["q"] - 22 * np.exp(-lt / 0.12))
        ok, buf = cv2.imencode(".jpg", u8[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, max(q, 12), cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_420])
        return cv2.imdecode(buf, cv2.IMREAD_COLOR)[..., ::-1]

    def __call__(self, img, t, dz=1.0, date=None, expo_mul=1.0, wb_mul=(1, 1, 1), hold=True):
        """une image de la vidéo au temps t (s). Cadence du capteur : l'image capturée est tenue jusqu'à la suivante."""
        if self.t_cut is None: self.t_cut = t
        lt = t - self.t_cut
        idx = int(np.floor(t * self.p["fps"] + 1e-6))
        if hold and idx == self.cap_idx and self.last_cap is not None:
            return self.last_cap
        s = self.sensor(img, lt, dz, date, expo_mul, wb_mul)
        out = cv2.resize(s, self.out_wh, interpolation=cv2.INTER_LINEAR) if self.out_wh else s
        self.cap_idx, self.last_cap = idx, out
        return out

    def needs_frame(self, t):
        """faux si l'image au temps t sera la même que la précédente (cadence du capteur) : inutile de la fabriquer."""
        return int(np.floor(t * self.p["fps"] + 1e-6)) != self.cap_idx or self.last_cap is None


def flash_photo(img, strength=1.0, cx=0.5, cy=0.42):
    """photo au flash de soirée (sur l'image propre) : le sujet au centre prend la lumière de face, dure et froide,
    le fond tombe dans le noir (la lumière du flash baisse avec la distance), la peau brille, les noirs sont bouchés."""
    h, w = img.shape[:2]
    f = (img.astype(F32) * (1 / 255)) ** 2
    yy, xx = np.mgrid[0:h, 0:w].astype(F32)
    r2 = ((xx / w - cx) / 0.42) ** 2 + ((yy / h - cy) / 0.50) ** 2
    Y = f[..., 0] * 0.3 + f[..., 1] * 0.59 + f[..., 2] * 0.11
    near = np.clip(cv2.GaussianBlur(Y, (0, 0), w * 0.03) * 3.0, 0, 1)                           # ce qui est clair et proche prend le flash
    light = 0.30 + 1.05 * np.exp(-r2 * 1.3) * (0.6 + 0.4 * near)
    light = 1 + (light - 1) * strength
    f = f * light[..., None] * np.array([0.97, 1.0, 1.07], F32)                                 # lumière froide du flash
    Y2 = f[..., 0] * 0.3 + f[..., 1] * 0.59 + f[..., 2] * 0.11
    spec = np.clip(Y2 - 0.28, 0, 1) ** 1.6 * 0.55 * strength                                     # brillance de la peau et des objets
    f += spec[..., None]
    f = np.sqrt(np.clip(f, 0, None))
    f = np.clip((f - 0.05) / 0.95, 0, 1)                                                         # noirs bouchés
    return (np.minimum(f, 1) * 255).astype(np.uint8)
