# Einmal gelaufen am 30.12.: Sandwueste nach Norden bis vor 18, Fluesse F5 und F7 aus den Kartenbildern genommen, Transwuestien (L21) aufgeteilt:
# trockener Sueden (T1) zur Sandwueste (L22), Wald im Norden zum Noerdlichen Urwald (L20). Aendert vegetation, zonen, karte, barrieren und g_L.
import json, math, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
N = json.load(open('globus/namen.json')); B, H = 4096, 2048
xy = lambda p: ((math.degrees(math.atan2(p[1], p[0])) + 180) / 360 * B, (90 - math.degrees(math.asin(p[2]))) / 180 * H)
def spur(k):
    m = np.zeros((H, B), bool); P = [xy(p) for p in N['F'][k - 1][3]]
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        for s in np.linspace(0, 1, int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 2): m[int(y0 + (y1 - y0) * s), int(x0 + (x1 - x0) * s)] = True
    return m
weg = nd.distance_transform_edt(~(spur(5) | spur(7))); bleibt = nd.distance_transform_edt(~(spur(6) | spur(8)))
L = np.array(Image.open('/tmp/alt/g_L.png').convert('RGBA')); T = np.array(Image.open('globus/g_T.png').convert('RGBA'))
px = lambda la, lo: (int((90 - la) / 180 * H), int((lo + 180) / 360 * B))
def teil(im, la, lo):
    y, x = px(la, lo); q = np.median(im[y - 4:y + 5, x - 4:x + 5].reshape(-1, 4), axis=0); l, _ = nd.label((np.abs(im.astype(int) - q) <= 12).all(2))
    k = l[y - 4:y + 5, x - 4:x + 5]; return l == np.bincount(k[k > 0]).argmax()
t1 = teil(T, 30, 57); t2 = teil(T, 12, 60); print('T1', t1.sum())
la = (90 - (np.arange(H) + .5) / H * 180)[:, None]; lo = ((np.arange(B) + .5) / B * 360 - 180)[None, :]
for f in ('vegetation', 'zonen', 'karte', 'barrieren'):
    a = np.asarray(Image.open(f'/tmp/alt/{f}.jpg').convert('RGB')).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    if f == 'vegetation': fluss = nd.binary_dilation((b > r + 18) & (weg < 14), iterations=3) & (weg < 16)   # die anderen Bilder zeigen denselben Lauf, nur duenner
    m = fluss & (bleibt > (10 if f == 'vegetation' else 6))
    print(f, 'ersetzt', m.sum()); _, (iy, ix) = nd.distance_transform_edt(m, return_indices=True); yy, xx = np.indices((H, B))
    sy, sx = np.clip(2 * iy - yy, 0, H - 1), np.clip(2 * ix - xx, 0, B - 1); schlecht = m[sy, sx]; sy, sx = np.where(schlecht, iy, sy), np.where(schlecht, ix, sx)
    c = a.copy(); c[m] = a[sy[m], sx[m]]; w = nd.gaussian_filter(m.astype(float), 1.5)[..., None]; c = c * (1 - w * .5) + nd.gaussian_filter(c, (1.5, 1.5, 0)) * w * .5
    if f == 'vegetation':   # Duenen aus dem Sueden der Wueste uebernehmen, Relief der alten Flaeche behalten
        dy = int(21 / 180 * H); q = np.roll(a, -dy, 0); sand = (q[..., 0] > 205) & (q[..., 0] - q[..., 2] > 45) & (q[..., 1] > 150); mitte = np.median(q[sand & t1], axis=0); print('Sandfarbe', mitte, 'gut', sand[t1].mean())
        s_ = ~nd.binary_dilation(~nd.binary_closing(sand, iterations=3), iterations=7)[..., None]; k = nd.gaussian_filter(s_.astype(float), (3, 3, 0)); q = q * k + mitte * (1 - k)
        hell = c.mean(2); hell = np.clip(hell / nd.gaussian_filter(hell, 25), .85, 1.12)[..., None]
        grenze = 32.2 + 1.1 * np.sin(lo / 2.3) + .7 * np.sin(lo * 1.7 + 1); U = nd.binary_closing(t1 | t2, iterations=14) & nd.binary_dilation(t1, iterations=16) & (bleibt > 26); zo = U & (la < grenze); ziel = nd.binary_erosion(zo, iterations=3).astype(float); x = nd.gaussian_filter(ziel, 3)[..., None] * (U[..., None])
        steppe = (c[..., 0] > 150)[..., None]; c = np.where(steppe, c * (1 - x) + q * hell * x, c)
    Image.fromarray(np.clip(c, 0, 255).astype('u1')).save(f'globus/{f}.jpg', quality=90)
# Landschaften
urw, trans, sand = teil(L, 48, -2), teil(L, 45, 45), teil(L, 18, 60); print('L', urw.sum(), trans.sum(), sand.sum())
strich = L[..., 3] >= 150; nah = lambda m, n: nd.binary_dilation(m, iterations=n)
sued = nd.binary_closing(t1, iterations=5) & nah(trans, 5); sued = nd.binary_opening(sued, iterations=4); q, n = nd.label(sued); sued = q == q[px(30, 57)]
wald = nd.binary_dilation(nd.binary_opening(trans & ~sued, iterations=9), iterations=3) & trans & ~sued; q, n = nd.label(wald); wald = q == np.bincount(q[q > 0]).argmax(); sued |= trans & ~wald & nah(sued, 25); neu = L.copy(); A = urw | wald; S = sand | (trans & sued)
fremd = lambda m: ~nah(~strich & ~nah(strich, 2) & ~m, 9)
for m, s in ((A, urw), (S, sand)):
    farbe = np.median(L[s], axis=0); neu[m] = farbe; innen = strich & fremd(m); innen = nah(innen, 3) & nah(m, 12) & fremd(m); neu[innen] = farbe
klar = ~strich & ~nah(strich, 2); q, n = nd.label(klar & ~A & ~S); gross = np.bincount(q.ravel()); gross[0] = 0; andere = (gross > 1500)[q]
naechste = nd.distance_transform_edt(~np.stack([A, S, andere]).any(0), return_indices=True)[1]; wem = np.where(A, 1, np.where(S, 2, 3))[naechste[0], naechste[1]]   # jeder Punkt zur naechsten Flaeche
AS = [(wem == 1) & nah(A, 14), (wem == 2) & nah(S, 14)]; fern = nd.distance_transform_edt(wem != 3) > 5
for m, s in zip(AS, (urw, sand)): neu[m & (fern | ~strich)] = np.median(L[s], axis=0)
grenze = nah(AS[0], 2) & nah(AS[1], 2) & fern; neu[grenze] = (120, 20, 20, 235)
Image.fromarray(neu).quantize(96, method=2, dither=0).save('globus/g_L.png')
