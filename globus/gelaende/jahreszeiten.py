"""Temperatur, Schnee und Packeis im Jahreslauf, passend zu Vegetation und Steckbriefen.

    python3 globus/gelaende/jahreszeiten.py paesse      Schnee und Temperatur auf jedem Pass aus daten/atlas/de/wege.yaml
    python3 globus/gelaende/jahreszeiten.py bilder      globus/t_*.png (Temperatur) und globus/g_schnee*.png (Schnee und Packeis)

Jahresmittel: Feld TS (an die Kulissen angeglichen, auch Bodenwärme), 6,5 Grad kälter je 1000 m; Jahresgang: drei Viertel des rohen
Klimamodells wie in skripte/veg.py. Das rohe Modell (klima.npz, Tm) allein ist im Gebirge viel zu kalt und passt nicht zum Buch.
Nahe jeder Kulisse gelten Winter- und Sommerwert ihres Steckbriefs. Monate: 0-2 Nordfrühling, 3-5 Nordsommer, 6-8 Nordherbst, 9-11 Nordwinter.
Schnee in mm Wasser; 100 mm sind gut ein Fuß gesetzter Schnee, ab da kommt kein Esel mehr durch.
"""
import json, math, os, re, sys
import numpy as np, yaml
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gelaende import lade, HIER
WURZEL = os.path.dirname(os.path.dirname(HIER)); ATLAS = os.path.join(WURZEL, 'daten/atlas/de')
ZU, STAPFEN = 100, 40
Z = lade(); S = Z['S']; K = np.load(os.path.join(HIER, 'klima.npz')); ts = cKDTree(S); tq = cKDTree(K['Q'])
W60 = json.load(open(os.path.join(ATLAS, 'grundlage/daten_v27.json')))['w']; P60 = np.array([w['p'] for w in W60])
BUCH = np.array([[int(x) for x in re.findall(r'(-?\d+)°', w['c'].replace('−', '-'))][:2] for w in W60], float)

def gewichte(p, baum, k):
    d, i = baum.query(p, k); w = 1 / (d + .01); return w / w.sum(-1, keepdims=True), i

def roh(p, H):
    "Temperatur 12 x Punkte in der Höhe H (m) und Monatsregen, ohne Angleichung an die Steckbriefe"
    w, i = gewichte(p, tq, 5); T = (K['Tm'][:, i] * w).sum(-1); R = (K['Rn'][:, i] * w).sum(-1) + 4
    v, j = gewichte(p, ts, 12)
    R = R / R.sum(0) * (Z['rg'][j] * v).sum(-1)
    return (Z['TS'][j] * v).sum(-1) - 6.5 * H / 1000 + .75 * (T - T.mean(0)), R

_h60 = np.maximum(Z['h'][ts.query(P60)[1]], 0) * 2000; _T, _ = roh(P60, _h60); _lo, _hi = _T.min(0), _T.max(0)
FEHLT = BUCH[:, 0] + (_T - _lo) / np.maximum(_hi - _lo, .1) * (BUCH[:, 1] - BUCH[:, 0]) - _T

def klima(p, H):
    p = np.atleast_2d(p); T, R = roh(p, H); d, i = cKDTree(P60).query(p)
    return T + FEHLT[:, i] * np.exp(-(np.degrees(d) / 2.3) ** 4), R

def schnee(T, R):
    s = np.zeros(T.shape[1]); aus = np.zeros_like(T)
    for _ in range(8):
        for m in range(12):
            s = s + R[m] * np.clip((1 - T[m]) / 4, 0, 1); s = s - np.minimum(s, np.maximum(T[m], 0) * 70); aus[m] = s
    return aus

def paesse():
    """Je Weg die Pässe: [Ort, Fuß, zwölf Zeichen]. '.' frei, 'o' Schnee, aber begehbar, 'X' zu, 'E' Gletscher (Schlitten, geht immer).
    Pässe am Gletscher sind zu, wenn auf den Anstiegen im Gebirge zu viel Schnee für die Esel liegt. Im Flachland hält Schnee niemanden auf."""
    D = json.load(open(os.path.join(WURZEL, 'globus/daten.json'))); aus = {}
    for k, w in yaml.safe_load(open(os.path.join(ATLAS, 'wege.yaml')))['wege'].items():
        if not w.get('paesse'): continue
        v = np.array(D['v'][k]); a = P60[int(k.split('-')[0]) - 1]
        if np.linalg.norm(v[0] - a) > np.linalg.norm(v[-1] - a): v = v[::-1]
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(v, axis=0), axis=1))]
        def ort(km):
            p = np.stack([np.interp(np.atleast_1d(km) / w['km'] * L[-1], L, v[:, j]) for j in range(3)], 1); return p / np.linalg.norm(p, axis=1)[:, None]
        u = 0; eis = []; hang = []
        for l, land, _ in w['abschnitte']:
            if land == 'eis': eis.append((u, u + l))
            if land == 'gebirge': hang += list(np.arange(u, u + l, 20.))
            u += l
        steil = np.zeros(12)
        if hang: p = ort(np.array(hang)); steil = schnee(*klima(p, np.maximum(Z['h'][ts.query(p)[1]], 0) * 2000)).max(1)
        for km, H in w['paesse']:
            q = ort(km); T, R = klima(q, H); s = schnee(T, R)[:, 0]; gl = any(x - 30 <= km <= y + 30 for x, y in eis)
            z = ''.join('X' if (steil[m] if gl else s[m]) > ZU else 'E' if gl else 'o' if s[m] > STAPFEN else '.' for m in range(12))
            aus.setdefault(k, []).append([[round(float(x), 4) for x in q[0]], int(H / .3 / 100 + .5) * 100, z])
    return aus

STUFEN = np.arange(-30, 40, 5)
FARBEN = np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in '3b1f6b 453b94 4a5cb4 4f82c8 63a6d6 8cc6e0 bfe0e6 eef0d2 fbe7a0 f9c86c f2a04c e27238 c8452e 9c2230 641324'.split()], float)

def bilder(ziel):
    "Je Monat t_<m>.jpg (Temperatur, Stufen von 5 Grad) und s_<m>.png (Schnee und Packeis), dazu t_j.jpg (Jahresmittel)"
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    os.makedirs(ziel, exist_ok=True); B, N = 2048, 1024
    lo = (np.arange(B) + .5) / B * 2 * np.pi - np.pi; la = np.pi / 2 - (np.arange(N) + .5) / N * np.pi; lo, la = np.meshgrid(lo, la)
    G = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1); i = ts.query(G)[1]
    h = np.maximum(Z['h'], 0) * 2000; meer = Z['oz'].astype(bool); T, R = klima(S, h); Tr, _ = roh(S, h); T = np.where(meer, Tr, T)
    s = schnee(T, R); s[:, meer] = 0; eis = Z['eis'].astype(bool) & ~meer | (Z['veg'] == 0) & (np.abs(S[:, 2]) > .2)
    H = gaussian_filter(np.where(meer, 0, h)[i], 1, mode=('nearest', 'wrap')); gx = np.gradient(H, axis=1) / np.maximum(np.cos(la), .15); gy = np.gradient(H, axis=0)
    licht = np.clip(1 - (gx + gy) / 900, .72, 1.18); m = meer[i]; ufer = (m != np.roll(m, 1, 0)) | (m != np.roll(m, 1, 1))
    def karte(t, name):
        b = FARBEN[np.digitize(gaussian_filter(t[i], 1.2, mode=('nearest', 'wrap')), STUFEN)] * licht[..., None]; b[ufer] = (40, 44, 52)
        Image.fromarray(np.clip(b, 0, 255).astype('u1')).save(os.path.join(ziel, name), quality=80)
    karte(T.mean(0), 't_j.jpg')
    for q in range(12):
        karte(T[q], f't_{q}.jpg'); x = s[q][i]; a = np.zeros((N, B, 4), 'u1')
        for wo, f in ((x > 5, (250, 252, 255, 120)), (x > STAPFEN, (250, 252, 255, 180)), (x > ZU, (252, 253, 255, 225)), ((meer & (T[q] < -2))[i], (214, 230, 242, 225)), (eis[i], (255, 255, 255, 245))): a[wo] = f
        Image.fromarray(a).quantize(8, method=2, dither=0).save(os.path.join(ziel, f's_{q}.png'), optimize=True)
    fl = 4 * np.pi * (1300 / 1.6) ** 2 / len(S); nord = S[:, 2] > 0
    print('Packeis in Quadratmeilen je Monat, Norden:', [int(round((meer & (T[q] < -2) & nord).sum() * fl, -3)) for q in range(12)], 'Süden:', [int(round((meer & (T[q] < -2) & ~nord).sum() * fl, -3)) for q in range(12)])
    print('Dauerhaftes Landeis:', round(eis.sum() * fl, -3), 'Schnee, Anteil am Land der Halbkugel, Norden:', [round(float(((s[q] > 5) | eis)[~meer & nord].mean()), 2) for q in range(12)], 'Süden:', [round(float(((s[q] > 5) | eis)[~meer & ~nord].mean()), 2) for q in range(12)])

if __name__ == '__main__' and sys.argv[1] == 'paesse':
    N = {w['n']: w['t'] for w in W60}; P = paesse()
    json.dump(P, open(os.path.join(ATLAS, 'grundlage/paesse.json'), 'w'), separators=(',', ':'))
    print('Monate: Nordfrühling, Nordsommer, Nordherbst, Nordwinter    . frei   o Schnee, aber begehbar   X zu   E Gletscher, Schlitten')
    for k, l in P.items(): print('%-6s %s – %s: ' % (k, *(N[int(x)] for x in k.split('-'))) + '  '.join(f'{f} Fuß ' + ' '.join(z[i:i + 3] for i in (0, 3, 6, 9)) for _, f, z in l))
if __name__ == '__main__' and sys.argv[1] == 'bilder': bilder(os.path.join(WURZEL, 'globus/jahr'))
