"""Formt die Inseln um das Meer der Mitte zu einem Kraterrand um (Jan, 31.12.2026, 10:52): Ziegeninsel und Drachenrücken als Sicheln, Pentaden im Norden,
Pentanesien im Süden, innen steil und tief, außen flach. Kulissen und Seewege bleiben. Zeichnet nur diesen Teil der Bilder neu, mit den Formeln aus bild.py, veg.py,
zonenbild.py, barr.py und ../jahreszeiten.py; gelaende.npz bleibt, wie es ist.   python3 globus/gelaende/skripte/kraterring.py [--schreiben]"""
import os, sys, json, math, numpy as np, cv2
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter, label, distance_transform_edt as edt
from scipy.spatial import cKDTree
HI = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(HI, '..', '..'); W_ = os.path.join(G, '..'); sys.path.insert(0, os.path.join(HI, '..'))
from gelaende import lade
Z = lade(); S = Z['S']; h = Z['h']; oz = Z['oz'].astype(bool); tr = cKDTree(S)
D = json.load(open(W_ + '/daten/atlas/de/grundlage/daten_v27.json')); GL = json.load(open(G + '/daten.json')); P = {w['n']: np.array(w['p']) for w in D['w']}
B, N = 4096, 2048; X0, X1, Y0, Y1 = 118, 228, 50, -40; x0, x1 = int(X0 / 360 * B), int(X1 / 360 * B); y0, y1 = int((90 - Y0) / 180 * N), int((90 - Y1) / 180 * N)   # Längen 0..360
lo = np.radians((np.arange(x0, x1) + .5) / B * 360); la = np.radians(90 - (np.arange(y0, y1) + .5) / N * 180); LO, LA = np.meshgrid(lo, la)
Q = np.stack([np.cos(LA) * np.cos(LO), np.cos(LA) * np.sin(LO), np.sin(LA)], -1); lod, lad = np.degrees(LO), np.degrees(LA)
xyz = lambda a, b: np.array([math.cos(math.radians(b)) * math.cos(math.radians(a)), math.cos(math.radians(b)) * math.sin(math.radians(a)), math.sin(math.radians(b))])
wi = lambda p, q=Q: np.degrees(np.arccos(np.clip(q @ p, -1, 1)))
d, j = tr.query(Q.reshape(-1, 3), k=4, workers=-1); w = 1 / (d + 3e-4) ** 2; w /= w.sum(1, keepdims=True); f = lambda a: (a[j] * w).sum(1).reshape(LO.shape)
H0 = f(np.where(oz, np.minimum(h, -.004), np.maximum(h, .004)))
g = np.random.default_rng(3).normal(size=(64, 64, 64))
def fbm(f0, ok, s=0):
    z = 0; a = 1; su = 0
    for o in range(ok): z = z + a * map_coordinates(g, [(Q[..., i] * f0 * 2 ** o + i * 31.7 + (o + s) * 17.3) % 64 for i in range(3)], order=1, mode='grid-wrap'); su += a; a *= .55
    return z / su
C = xyz(173, 2); r0 = wi(C); e = np.cross([0, 0, 1], C); e /= np.linalg.norm(e); no = np.cross(C, e); th = np.degrees(np.arctan2(Q @ e, Q @ no)) % 360   # 0 = Norden, 90 = Osten
wob = 1.1 * fbm(5, 3, 1) + .55 * fbm(16, 3, 5); r = r0 + wob; RK = 27.3 - 2.9 * np.exp(-(((th + 180) % 360 - 180 + 8) / 26) ** 4)   # im Norden enger, damit der Seeweg 24-59 außen vorbeikommt
st = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
H = H0.copy(); tief = -.62 - .22 * st(25 - r0, 0, 16) + .03 * fbm(7, 3, 3)
# alte Pentaden, altes Pentanesien (die kleinen Inseln der Mitte) und was von der Kleinen Ziegeninsel im Modell steht, versinken
def senke(lo_, la_, rad, rand=2.5):
    global H
    m = 1 - st(wi(xyz(lo_, la_)) + .8 * wob, rad - rand, rad); H = H * (1 - m) + np.minimum(H, -.6 + .03 * fbm(7, 3, 3)) * m
for a in ((160.5, 41, 5.6), (167.5, 36.5, 7.5), (171.3, 29.5, 6.5), (172, -14.5, 6), (178, -21, 9), (184, -28, 7), (187.5, -32, 5)): senke(*a)
innen = 1 - st(r - RK, -2.7, -1.1); urlaub = np.exp(-(wi(xyz(187.6, 22.6)) / 8.2) ** 8); H = H * (1 - innen * (1 - urlaub)) + np.minimum(H, tief) * innen * (1 - urlaub)
# der Rand: Profil quer (innen Steilwand, außen sanft) mal Hülle längs
q = r - RK; prof = lambda b: np.where(q < 0, 1 - (np.abs(q) / 1.75) ** 1.7, 1 - (np.maximum(q, 0) / b) ** 1.15)
neuland = np.full(H.shape, -9.)
def bogen(a, b, ho, br, sp=6):   # Bogen von a bis b Grad, Höhe ho, Breite nach außen br, Spitzen auslaufend
    global neuland
    m = ((b - a) % 360) / 2; u = np.abs((th - (a + m) + 180) % 360 - 180) + 1.3 * fbm(11, 4, 11); lang = np.clip((m - u) / sp, -1, 1); sp_ = np.clip(lang, 0, 1) ** .5
    b_ = br * (.35 + .65 * sp_) * (1 + .5 * fbm(14, 3, 4)); quer = np.where(q < 0, 1 - (np.abs(q) / (1.0 + .5 * sp_)) ** 1.6, 1 - np.maximum(q, 0) / b_)
    neuland = np.maximum(neuland, np.where(lang > 0, ho * (quer * (.45 + .55 * sp_) + .40 * fbm(22, 5, 7) + .22 * fbm(75, 4, 13)), -9) - .12 * (1 - sp_))
bogen(271, 314, .62, 3.0, 9); bogen(51, 92, .55, 3.0, 7); bogen(88, 114, .40, .55, 8)
for a, b, ho, br in ((332, 339, .5, 1.5), (342.5, 351, .6, 1.7), (354.5, 361.5, .5, 1.5), (365, 371, .5, 1.4), (374.5, 379, .42, 1.2), (138, 150, .5, 1.9), (154, 171, .6, 2.1), (175, 182, .45, 1.5), (203.5, 211, .5, 1.5), (223, 231, .42, 1.5)): bogen(a % 360, b % 360, ho, br, 3.2)
H = np.maximum(H, neuland); nl = neuland > .002; ab = edt(~nl) * 360 / B; seite = st(q, -1.2, .8)   # Schelf: außen breit, innen fast keiner
sock = -.05 - ab * (.115 * seite + .75 * (1 - seite)) * (1 + .7 * fbm(9, 4, 9)) + .05 * fbm(24, 3, 2); H = np.maximum(H, np.where(nl | (sock < -.62), -9, np.minimum(sock, -.01)))
nah = np.exp(-(wi(P[59]) / 3.1) ** 6); H = H * (1 - nah) + H0 * nah; nah = np.maximum(np.exp(-(wi(P[14]) / 2.0) ** 6), np.exp(-(wi(P[24]) / 6) ** 6)); H = H * (1 - nah) + H0 * nah
# Seewege freihalten
land = H > 0; alt = H0 > 0; l_, _ = label(land); idx = lambda p: (int((90 - math.degrees(math.asin(p[2] / np.linalg.norm(p)))) / 180 * N) - y0, int((math.degrees(math.atan2(p[1], p[0])) % 360) / 360 * B) - x0)
naeh = edt(~land) * 360 / B; schlecht = {}
for k, v in GL['v'].items():
    v = np.array(v); v = np.vstack([v[i] + (v[i + 1] - v[i]) * t for i in range(len(v) - 1) for t in np.linspace(0, 1, 12, False)])
    for p in v:
        a, b = idx(p)
        if 0 <= a < land.shape[0] and 0 <= b < land.shape[1] and min(np.linalg.norm(p / np.linalg.norm(p) - P[n]) for n in (59, 14, 24, 33, 55, 30)) > .035 and naeh[a, b] < .5 and not alt[a, b]: schlecht.setdefault(k, []).append((round(math.degrees(math.atan2(p[1], p[0])) % 360, 1), round(math.degrees(math.asin(p[2])), 1), round(float(naeh[a, b]), 1)))
print('Wege zu nah am Land:', {k: v[::12] for k, v in schlecht.items()})
fl = np.cos(LA) * (2 * math.pi / B) * (math.pi / N) * 1300 ** 2 / 1.6 ** 2; groesse = {}
for i in range(1, l_.max() + 1):
    m = l_ == i
    if (fl * m).sum() > 60: c = (Q * m[..., None]).sum((0, 1)); c /= np.linalg.norm(c); print('Insel', round(math.degrees(math.atan2(c[1], c[0])) % 360, 1), round(math.degrees(math.asin(c[2])), 1), round(float((fl * m).sum())), 'Quadratmeilen')
# Zeichnen
k4 = 1; Hs = gaussian_filter(H, .9); gy, gx = np.gradient(Hs); cl = np.maximum(np.cos(la), .06)[:, None]; sh = np.where(H > 0, 1 + np.tanh((-gx / cl - gy) * 26) * .42, 1)[..., None]; H3 = H[..., None]
see_ = np.array([112, 184, 204.]) + (np.array([24, 72, 122.]) - np.array([112, 184, 204.])) * np.clip(-H3 / .55, 0, 1) ** .7
trop = np.array([28, 110, 52.]); kuehl = np.array([44, 104, 72.]); t_ = np.clip((np.abs(lad) - 21 + 3 * fbm(9, 3, 2)) / 6, 0, 1)[..., None]; V = trop * (1 - t_) + kuehl * t_
V = V * (1 + .22 * fbm(170, 2)[..., None]); weide = np.clip((H3 - .62 + .1 * fbm(30, 3)[..., None]) / .12, 0, 1); V = V * (1 - weide) + np.array([150, 166, 112.]) * weide; V = V * (1 + (sh - 1) * .85) + 6 * fbm(60, 3)[..., None]
q8 = float(np.quantile(h[Z['U'] > .3], .83)); q5 = float(np.quantile(h[Z['U'] > .3], .35)); K = np.array([62, 126, 66.]) * (1 - .35 * t_) + np.array([74, 106, 86.]) * .35 * t_; fe = np.clip((H3 - q5 * .75) / (.6 * q8), 0, 1) * .8; K = (K * (1 - fe) + np.array([140, 112, 86.]) * fe) * sh
ZO = K * .26 + np.array([92, 178, 72.]) * sh ** 1.15 * .74
bach = np.zeros(H.shape, 'u1')
for a0, seed in ((283, 1), (292, 2), (301, 3), (308, 4)):
    pk = []
    for i, r_ in enumerate(np.linspace(27.2, 32, 30)):
        a = math.radians(a0 + 1.1 * math.sin(i * .55 + seed) + .5 * math.sin(i * 1.3 + 2 * seed)); p = C * math.cos(math.radians(r_)) + (no * math.cos(a) + e * math.sin(a)) * math.sin(math.radians(r_)); y, x_ = int((90 - math.degrees(math.asin(p[2]))) / 180 * N) - y0, int((math.degrees(math.atan2(p[1], p[0])) % 360) / 360 * B) - x0
        if H[y, x_] < 0: break
        pk.append((x_, y))
    if len(pk) > 3: cv2.polylines(bach, [np.array(pk)], False, 255, 1, cv2.LINE_AA)
bach = cv2.GaussianBlur(bach, (3, 3), 0).astype(float)[..., None] / 255
aussen = edt(~land) * 360 / B; strand = (np.clip((.24 + .10 * fbm(60, 3) - aussen) / .1, 0, 1) * ~land * np.where(q < -1, .25, .85))[..., None]; schl = np.array([146, 136, 112.]) + 6 * fbm(200, 2)[..., None]
bi = {}
for n_, F in (('vegetation', V), ('karte', K), ('zonen', ZO)):
    x = np.where(H3 > 0, F, see_); x = x * (1 - strand) + schl * strand; bi[n_] = x * (1 - bach) + np.array([48, 108, 160.]) * bach
x = bi['karte']; bi['barrieren'] = x * .45 + x.mean(-1, keepdims=True) * .55 * .98 + 8
neu = (np.abs(H - H0) > .006) | (r0 < 25.5) & (urlaub < .3); neu &= (wi(P[59]) > 2.4); neu = neu | (lod > 156.5) & (lod < 176) & (lad > -5) & (lad < 18)
m = np.clip(gaussian_filter(cv2.dilate(neu.astype('u1'), np.ones((7, 7))).astype(float), 2.2), 0, 1)[..., None]
rand = np.minimum.reduce([np.arange(LO.shape[1])[None] * np.ones(LO.shape), (LO.shape[1] - 1 - np.arange(LO.shape[1]))[None] * np.ones(LO.shape), np.arange(LO.shape[0])[:, None] * np.ones(LO.shape), (LO.shape[0] - 1 - np.arange(LO.shape[0]))[:, None] * np.ones(LO.shape)]); m = m * np.clip(rand / 20, 0, 1)[..., None]
ziel = G if '--schreiben' in sys.argv else '/tmp/ring'; os.makedirs(ziel + '/jahr', exist_ok=True); spalten = (np.arange(x0, x1) + B // 2) % B
for n_, F in bi.items():
    im = np.array(Image.open(f'{G}/{n_}.jpg').convert('RGB')).astype(float); s = im[y0:y1][:, spalten]; im[y0:y1, spalten] = s * (1 - m) + F * m; Image.fromarray(im.round().clip(0, 255).astype('u1')).save(f'{ziel}/{n_}.jpg', quality=90)
# Temperaturkarten: neues Land und neues Meer mit dem Klima aus ../jahreszeiten.py
import jahreszeiten as JZ
sel = [slice(None, None, 2)] * 2; Q2 = Q[::2, ::2]; H2 = H[::2, ::2]; L2 = H2 > 0; sp2 = spalten[::2] // 2; ml = m[::2, ::2, 0] > .3; hm = np.maximum(H2, 0) * 2000
T = np.where(L2.ravel(), JZ.klima(Q2.reshape(-1, 3), hm.ravel())[0], JZ.roh(Q2.reshape(-1, 3), np.zeros(hm.size))[0]).reshape(12, *H2.shape)
hg = gaussian_filter(hm, 1); licht = np.clip(1 - (np.gradient(hg, axis=1) / np.maximum(np.cos(LA[::2, ::2]), .15) + np.gradient(hg, axis=0)) / 900, .72, 1.18); ufer = (L2 != np.roll(L2, 1, 0)) | (L2 != np.roll(L2, 1, 1))
for n_, t in [('j', T.mean(0))] + [(str(q_), T[q_]) for q_ in range(12)]:
    b_ = JZ.FARBEN[np.digitize(gaussian_filter(t, 1.2), JZ.STUFEN)] * licht[..., None]; b_[ufer] = (40, 44, 52); im = np.array(Image.open(f'{G}/jahr/t_{n_}.jpg').convert('RGB')); y = slice(y0 // 2, y0 // 2 + H2.shape[0]); s_ = im[y][:, sp2]; s_[ml] = np.clip(b_[ml], 0, 255); im[y, sp2] = s_; Image.fromarray(im).save(f'{ziel}/jahr/t_{n_}.jpg', quality=78)
# Namensebenen, Bilder mit Palette: Meere (0 Land, 1 Nord- und Südmeer, 2 Heller, 3 Dunkler Ozean, 4 Meer der Mitte, 6 Grenzlinie) und Wälder (1 Fläche, 5 Rand)
from scipy.ndimage import binary_erosion
for c in 'MW':
    im = Image.open(f'{G}/g_{c}.png'); im.load(); tp = im.info['transparency']; a = np.array(im); assert a.shape == (N, B)
    v = a[y0:y1][:, spalten]; mm = (m[..., 0] > .3) | (r0 < 27); ln = H > 0
    if c == 'M':
        mm = (r0 < 36) & (rand > 40); gut = np.isin(v, (1, 2, 3)); near = edt(~gut, return_indices=True)[1]; sea = v[near[0], near[1]]; sea[q < 0] = 4; sea[ln] = 0
        rd = np.zeros(ln.shape, bool); rd[1:] |= sea[1:] != sea[:-1]; rd[:, 1:] |= sea[:, 1:] != sea[:, :-1]; rd &= ~binary_erosion(~ln, iterations=2) == False; sea[rd] = 6; v[mm] = sea[mm]
    else:
        neu_ = ln & (th < 330) & (th > 45) & ((th < 118) | (th > 268)); v[mm] = np.where(neu_, np.where(binary_erosion(neu_, iterations=2), 1, 5), 0)[mm]
    a[y0:y1, spalten] = v; n_ = Image.fromarray(a, 'P'); n_.putpalette(im.getpalette()); n_.save(f'{ziel}/g_{c}.png', optimize=True, transparency=tp)
np.savez('/tmp/ring/feld.npz', H=H, H0=H0, m=m[..., 0], x0=x0, y0=y0, spalten=spalten)
