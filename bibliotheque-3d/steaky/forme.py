"""Les mesures de Steaky, partagées par la peinture et la sculpture. Relevées sur ses portraits de la Porkopédia.
Mètres. Repère de la pièce : x vers la droite de l'image, z vers le haut, y vers le fond ; la face regarde vers -y."""
import numpy as np
COTE = .30; X0, Z0 = -.15, 0.      # la face est peinte dans un carré de 30 cm
def px(a): a = np.asarray(a, float); return np.stack([(a[:, 0] - 575) * .0003, (1025 - a[:, 1]) * .0003], 1)
CONTOUR = px([(700, 40), (790, 56), (850, 92), (884, 150), (893, 230), (912, 310), (957, 380), (985, 445), (999, 550), (992, 680), (955, 790), (880, 890), (770, 965), (620, 1012), (420, 1025), (310, 992), (222, 905), (175, 800), (152, 670), (158, 530), (188, 400), (232, 300), (292, 205), (375, 130), (480, 80), (590, 50)])
YEUX = [(-.0345, .2435), (.0350, .2455)]; R_OEIL = .0212      # centre des deux globes sur la face, rayon
BOUCHE = (.004, .130, .0615, .0235)      # centre x, z, demi-largeur, demi-hauteur
EPAIS = .074; PENCHE = 17.      # épaisseur de la tranche, inclinaison vers l'arrière (degrés)
def boucle(P, n=24):
    """Courbe fermée lisse par tous les points."""
    a, b, c, d = np.roll(P, 1, 0), P, np.roll(P, -1, 0), np.roll(P, -2, 0); t = (np.arange(n) / n)[:, None, None]
    return (.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)).transpose(1, 0, 2).reshape(-1, 2)
