"""Le relief autour de Couennefort : celui de la campagne déjà dessinée, et plat sous la ville entière et ses faubourgs."""
import numpy as np
_y = np.array([60, 90, 130, 180, 240, 300, 420, 560, 750, 1000, 1400, 1900, 2600, 3500, 4600, 6000.]); _z = np.array([-2, -4, -6.5, -8, -9, -9, -8, -7.5, -7, -6, -7, -6, 1, 11, 21, 23.])
def bruit(x, y, g_): r_ = np.random.default_rng(g_); return sum(np.sin(x * r_.normal(0, 1) + y * r_.normal(0, 1) + r_.uniform(0, 6)) for _ in range(9)) / 3
def relief(x, y):
    r = np.maximum(np.hypot(x, y * .98), 60); return np.interp(np.log(r), np.log(_y), _z) + .5 * bruit(x / 60, y / 60, 1) + 2.2 * bruit(x / 330, y / 500, 1) * np.clip((r - 900) / 900, 0, 1) + 20 * bruit(x / 1300, y / 1100, 2) * np.clip((r - 2400) / 1800, 0, 1)
PLATS = [(-176, 36, -118, 24), (-176, -24, 24, 166), (36, 160, -92, 12), (-24, 16, 24, 88)]      # x0, x1, y0, y1
def loin_de_la_ville(x, y): return np.minimum.reduce([np.hypot(np.maximum(np.maximum(a - x, x - b), 0), np.maximum(np.maximum(c - y, y - d), 0)) for a, b, c, d in PLATS])
def relief_ville(x, y): t = np.clip((loin_de_la_ville(x, y) - 2) / 110, 0, 1); t = t * t * (3 - 2 * t); return -.14 * (1 - t) + relief(x, y) * t
