# Einmal gelaufen am 30.12.: Der Drudische Wald endet im Norden am Kulturland des Klaren Flusses (vorher: Urwald samt gerodetem Land). Aendert g_W.png
import sys, json, math, numpy as np
sys.path.insert(0, 'globus/gelaende')
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from gelaende import lade
Z = lade(); g = np.array(Image.open('/tmp/alt/g_W.png').convert('RGBA')); H, B = g.shape[:2]
la = 90 - (np.arange(H) + .5) / H * 180; lo = (np.arange(B) + .5) / B * 360 - 180
px = lambda a, o: (int((90 - a) / 180 * H), int((o + 180) / 360 * B))
strich = g[..., 3] >= 150; y, x = px(-36, 80); l, _ = nd.label(g[..., 3] > 30); w = l == l[y, x]
q = np.median(g[y - 4:y + 5, x - 4:x + 5].reshape(-1, 4), axis=0); fl, _ = nd.label((np.abs(g.astype(int) - q) <= 14).all(2)); fl = fl == fl[y, x]; print('Flaeche', fl.sum(), la[np.where(fl.any(1))[0][[0, -1]]], lo[np.where(fl.any(0))[0][[0, -1]]])
Y0, Y1, X0, X1 = px(5, 0)[0], px(-60, 0)[0], px(0, 42)[1], px(0, 126)[1]; LO, LA = np.meshgrid(np.radians(lo[X0:X1]), np.radians(la[Y0:Y1]))
i = cKDTree(Z['S']).query(np.stack([np.cos(LA) * np.cos(LO), np.cos(LA) * np.sin(LO), np.sin(LA)], -1))[1]
f = nd.binary_closing(fl, iterations=8)[Y0:Y1, X0:X1]   # Seen und Flusslinien schliessen
kult = nd.binary_opening(nd.binary_closing(Z['veg'][i] == 12, iterations=6), iterations=3); kult = nd.binary_dilation(kult, iterations=2)
strom = np.zeros((H, B), bool)
for k in (35, 37):
    P = [((math.degrees(math.atan2(p[1], p[0])) + 180) / 360 * B, (90 - math.degrees(math.asin(p[2]))) / 180 * H) for p in json.load(open('globus/namen.json'))['F'][k - 1][3]]
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        for s in np.linspace(0, 1, 60): strom[int(y0 + (y1 - y0) * s), int(x0 + (x1 - x0) * s)] = True
strom = nd.binary_dilation(strom, iterations=9)[Y0:Y1, X0:X1]
r = nd.binary_opening(f & ~kult & ~strom, iterations=4); t, n = nd.label(r); a0 = y - Y0, x - X0; r = t == t[a0]; r = nd.binary_fill_holes(r) & ~kult
kante = nd.binary_dilation(r, iterations=2) & ~nd.binary_erosion(r, iterations=1); teil = g[Y0:Y1, X0:X1]; alt = teil.copy(); weg = nd.binary_dilation(f, iterations=9) & ~r
andere = nd.binary_opening((alt[..., 3] > 30) & (alt[..., 3] < 150) & ~nd.binary_dilation(f, iterations=1), iterations=6); wa = nd.distance_transform_edt(~andere)
teil[weg & (wa > 9)] = 0; teil[r & ~nd.binary_dilation(strich[Y0:Y1, X0:X1] & (wa < 12), iterations=1)] = q; teil[kante & (wa > 9)] = (10, 50, 15, 250)
rest = (teil[..., 3] > 0) & (nd.distance_transform_edt(~r) > 5) & (wa > 9) & nd.binary_dilation(f, iterations=14); teil[rest] = 0
Image.fromarray(g).quantize(96, method=2, dither=0).save('globus/g_W.png')
typ = Z['veg']; I = np.unique(i[r]); laub, trop = I[typ[I] == 3], I[typ[I] == 5]; km = 4 * math.pi * 2600 ** 2 / 7e5; print('Laubwald', len(laub) * km, 'Tropenwald', len(trop) * km)
d = nd.distance_transform_edt(r & (Z['veg'][i] == 3)); a, b = np.unravel_index(d.argmax(), d.shape); print('Mitte', la[Y0 + a], lo[X0 + b])
m = Z['S'][laub].mean(0); m /= np.linalg.norm(m); print('Schwerpunkt', math.degrees(math.asin(m[2])), math.degrees(math.atan2(m[1], m[0])))
