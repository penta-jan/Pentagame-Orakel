"""Nimmt die Kleine Ziegeninsel (8° Nord, 164° Ost) samt ihrem Schelf aus allen Bildern (Jan, 30.12.2026, 20:46). Läuft einmal;
gelaende.npz bleibt, wie es ist.    python3 globus/gelaende/skripte/kleine_ziegeninsel.py"""
import os, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, median_filter, distance_transform_edt
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); rng = np.random.default_rng(12)
def feld(H, B): return np.meshgrid(90 - (np.arange(H) + .5) / H * 180, (np.arange(B) + .5) / B * 360 - 180, indexing='ij')
# Rand des Schelfs der Ziegeninsel: Länge je Breite
KB, KL = [-5, -1, 2, 4, 7, 11, 13.5, 15.2, 16.6, 18], [154.2, 155, 156.6, 157.4, 158.0, 158.6, 160.6, 163.6, 165.6, 165.8]
for f in ('karte', 'vegetation', 'zonen', 'barrieren'):
    p = f'{G}/{f}.jpg'; im = np.array(Image.open(p).convert('RGB')).astype(float); H, B = im.shape[:2]; la, lo = feld(H, B)
    r = sum(a * gaussian_filter(rng.normal(size=(H, 512)), s) / gaussian_filter(rng.normal(size=(H, 512)), s).std() for a, s in ((.45, 14), (.25, 5), (.12, 2))); r = np.tile(r, (1, B // 512))
    k = (la > -5) & (la < 17.2) & (lo > 153) & (lo < 175.8); weg = k & (lo > np.interp(la, KB, KL) + r); tief = np.median(im[(abs(la + 6) < 1) & (abs(lo - 170) < 3)], 0)
    d = distance_transform_edt(~weg) * 360 / B; m = np.where(k & ~weg, .55 * np.clip(1 - d / 1.6, 0, 1), 0)[..., None]   # zum Rand hin dunkler
    im = im * (1 - m) + tief * m; im[weg] = tief; Image.fromarray(im.round().clip(0, 255).astype('uint8')).save(p, quality=90)
for f in sorted(os.listdir(G + '/jahr')):
    if not f.startswith('t_'): continue
    p = f'{G}/jahr/{f}'; im = np.array(Image.open(p).convert('RGB')); H, B = im.shape[:2]; x = lambda l: int((l + 180) / 360 * B); y = lambda b: int((90 - b) / 180 * H)
    a, b, m = x(158.6), x(169.4), x(164); s = slice(y(13), y(3)); gl = lambda t: median_filter(t, (25, 1, 1)); im[s, a:m] = gl(im[s, a - 1:a]); im[s, m:b] = gl(im[s, b:b + 1]); Image.fromarray(im).save(p, quality=78)
p = G + '/g_M.png'; q = Image.open(p); im = np.array(q); H, B = im.shape; x = lambda l: int((l + 180) / 360 * B); y = lambda b: int((90 - b) / 180 * H)
s = (slice(y(13.5), y(2.5)), slice(x(158.4), x(169.6))); rand = np.r_[im[s[0].start - 1, s[1]], im[s[0].stop, s[1]], im[s[0], s[1].stop]]; print('Meer am Rand', np.unique(rand, return_counts=True)); im[s] = np.bincount(rand).argmax()
n = Image.fromarray(im, q.mode)
if q.mode == 'P': n.putpalette(q.getpalette())
n.save(p, optimize=True)
