# Einmal gelaufen am 30.12.: alle Waldflaechen (g_W.png) enden am Kulturland; Stuecke unter 25.000 km2 (Rohmass) entfallen. Der Westwald zerfaellt in zwei Waelder.
import sys, math, numpy as np
sys.path.insert(0, 'globus/gelaende')
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from gelaende import lade
Z = lade(); g = np.array(Image.open('globus/g_W.png').convert('RGBA')); H, B = g.shape[:2]
la = 90 - (np.arange(H) + .5) / H * 180; lo = (np.arange(B) + .5) / B * 360 - 180; LO, LA = np.meshgrid(np.radians(lo), np.radians(la))
i = cKDTree(Z['S']).query(np.stack([np.cos(LA) * np.cos(LO), np.cos(LA) * np.sin(LO), np.sin(LA)], -1).astype('f4'))[1]
strich = g[..., 3] >= 150; voll = (g[..., 3] > 30) & ~strich
kult = nd.binary_opening(nd.binary_closing(Z['veg'][i] == 12, iterations=5), iterations=3); kult = nd.binary_dilation(kult, iterations=2)
fl = np.cos(np.radians(la))[:, None] * np.ones(B); km = 4 * math.pi * 2600 ** 2 / fl.sum()
wald = nd.binary_opening(voll & ~kult, iterations=2); t, n = nd.label(nd.binary_closing(wald, iterations=2) & ~strich & ~kult); a = nd.sum(fl, t, range(n + 1)) * km
kern = (a > 25000)[t] & (t > 0) & (voll | (g[..., 3] < 30))
kern |= nd.binary_dilation(kern, iterations=2) & voll & ~kult; dist = nd.distance_transform_edt(~kern)
neu = g.copy(); beruehrt = nd.binary_dilation(kult & nd.binary_dilation(voll | strich, iterations=8), iterations=12)
neu[beruehrt & ~kern & ~(strich & (dist < 7) & ~kult)] = 0; neu[~kern & (dist > 8)] = 0
kante = nd.binary_dilation(kern, iterations=2) & ~nd.binary_erosion(kern, iterations=1) & nd.binary_dilation(kult, iterations=5); neu[kante] = (10, 50, 15, 250)
Image.fromarray(neu).quantize(96, method=2, dither=0).save('globus/g_W.png')
