"""Des séquences vidéo à la place des images fixes (passation Kling, 18 déc. 2026).

Quand un plan existe en vidéo (animé depuis son image par Kling ou un autre modèle), le clip prend la vidéo au lieu
de la photo, sans rien changer d'autre : même cadrage, mêmes appareils, même montage. Les plans sans vidéo restent
des photos. La convention : DOSSIER/Videos/<même nom que l'image>.mp4 (ex. Images/017.jpg -> Videos/017.mp4).

    R = Rushes(dossier_videos, largeur=960)
    R.has(n) ; R.frame(n, t) -> image RGB uint8 au temps t (s) de la séquence, en aller-retour si t dépasse la fin.
Chaque séquence est lue une fois et gardée en mémoire (les 4 dernières), réduite à `largeur` pixels de large.
"""
import os, cv2, numpy as np


class Rushes:
    def __init__(self, dossier, nom=lambda n: f"{n:03d}.mp4", largeur=960, garde=10):
        self.d, self.nom, self.w, self.garde = dossier, nom, largeur, garde; self.cache = {}

    def path(self, n): return os.path.join(self.d, self.nom(n))
    def has(self, n): return os.path.exists(self.path(n))

    def _load(self, n):
        if n in self.cache: return self.cache[n]
        cap = cv2.VideoCapture(self.path(n)); fps = cap.get(cv2.CAP_PROP_FPS) or 24.0; fr = []
        while True:
            ok, f = cap.read()
            if not ok: break
            h, w = f.shape[:2]
            if w > self.w: f = cv2.resize(f, (self.w, int(h * self.w / w)), interpolation=cv2.INTER_AREA)
            fr.append(f[..., ::-1].copy())
        cap.release()
        if len(self.cache) >= self.garde: self.cache.pop(next(iter(self.cache)))
        self.cache[n] = (fr, fps)
        return self.cache[n]

    def duree(self, n): fr, fps = self._load(n); return len(fr) / fps

    def frame(self, n, t, aller_retour=False):
        """l'image au temps t ; par défaut on s'arrête sur la dernière image plutôt que de repartir à l'envers
        (une vidéo qui recule se voit tout de suite : les gens marchent à reculons)."""
        fr, fps = self._load(n); N = len(fr)
        if N == 1: return fr[0]
        k = int(max(t, 0) * fps)
        if not aller_retour: return fr[min(k, N - 1)]
        k %= (2 * N - 2); k = k if k < N else 2 * N - 2 - k
        return fr[k]
