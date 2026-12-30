# Namenlose Einoede (L45): Steppe beiderseits der Schlucht des Klaren Flusses, von Drudien (L27) abgetrennt. Einmal gelaufen am 30.12.; aendert g_L.png
import sys, math, numpy as np
sys.path.insert(0, 'globus/gelaende')
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from gelaende import lade
a = np.array(Image.open('globus/g_L.png').convert('RGBA')); t = np.array(Image.open('globus/g_T.png').convert('RGBA')); H, B = a.shape[:2]
px = lambda la, lo: (int((90 - la) / 180 * H), int((lo + 180) / 360 * B))
def teil(im, la, lo):  # zusammenhaengende Flaeche gleicher Fuellfarbe um einen Punkt
    y, x = px(la, lo); q = np.median(im[y - 4:y + 5, x - 4:x + 5].reshape(-1, 4), axis=0); l, _ = nd.label((np.abs(im.astype(int) - q) <= 12).all(2))
    k = l[y - 4:y + 5, x - 4:x + 5]; k = np.bincount(k[k > 0]).argmax(); return l == k
einode = teil(t, -18, 57) | teil(t, -24, 60)
rand = teil(a, -17, 50); d27 = teil(a, -22, 60) | teil(a, -28, 55) | teil(a, -18, 63)
la = 90 - (np.arange(H) + .5) / H * 180; lo = (np.arange(B) + .5) / B * 360 - 180
print('Rand', rand.sum(), 'Laenge', lo[np.where(rand.any(0))[0][[0, -1]]], 'Breite', la[np.where(rand.any(1))[0][[0, -1]]], 'L27', d27.sum(), 'Einoede', einode.sum())
zu = lambda m, n: nd.binary_closing(np.pad(m, 20), iterations=n)[20:-20, 20:-20]
m = zu((einode & zu(d27 | rand, 6)) | rand, 9); m = nd.binary_fill_holes(m); m = nd.binary_opening(m, iterations=4); l, n = nd.label(m); m = l == l[px(-20, 58)]
m &= ~teil(a, 0, 40) & ~teil(a, 20, 56) & ~teil(a, 3, 72)   # nicht ins Steinmeer, in die Sandwueste oder nach Ostien
linie = a[..., 3] >= 150; innen = nd.binary_erosion(m, iterations=7); um = nd.binary_dilation(m, iterations=2) & ~nd.binary_erosion(m, iterations=1)
neu = a.copy(); neu[m] = (176, 150, 60, 60); neu[um & ~nd.binary_dilation(linie & ~innen, iterations=3)] = (120, 20, 20, 235); neu[linie & ~innen] = a[linie & ~innen]
Image.fromarray(neu).quantize(96, method=2, dither=0).save('globus/g_L.png')
S = lade()['S']; i = (90 - np.degrees(np.arcsin(S[:, 2]))) / 180 * H; j = (np.degrees(np.arctan2(S[:, 1], S[:, 0])) + 180) / 360 * B
w = m[np.clip(i.astype(int), 0, H - 1), np.clip(j.astype(int), 0, B - 1)]; c = S[w].mean(0); c /= np.linalg.norm(c)
print('km2', w.sum() * 4 * math.pi * 2600 ** 2 / len(S), 'Mitte', c.round(4).tolist(), math.degrees(math.asin(c[2])), math.degrees(math.atan2(c[1], c[0])))
