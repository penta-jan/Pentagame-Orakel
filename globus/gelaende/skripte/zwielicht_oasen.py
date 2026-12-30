"""Rückt die Oasen 34 Reisighütten (82 Bildpunkte, 7,2 Grad) und 17 Aschegärten (42, 3,7 Grad) nach Westen in die Zwielicht-Zone
(Jan, 30.12.2026, 19:49): Bilder, Lage, Linien der Segelwege, Meilen und Wind. Läuft einmal, auf dem Stand vor der Verlegung;
gelaende.npz bleibt, wie es ist (dort liegen die Oasen noch am alten Platz).    python3 globus/gelaende/skripte/zwielicht_oasen.py [--schreiben]"""
import os, re, sys, json, itertools, numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, gaussian_filter
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
W_ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); sys.path.insert(0, W_ + '/globus/gelaende')
from gelaende import lade
GR = W_ + '/daten/atlas/de/grundlage/'; WY = W_ + '/daten/atlas/de/wege.yaml'
SCHIEB = {34: 82, 17: 42}; grad = lambda px: px * 360 / 4096
fl = lambda v: (lambda q: q / np.linalg.norm(q, axis=1)[:, None])(np.array(v, float))
def dreh(p, g):  # g Grad nach Westen
    c, s = np.cos(np.radians(g)), np.sin(np.radians(g)); p = np.array(p, float); return np.c_[p[:, 0] * c + p[:, 1] * s, -p[:, 0] * s + p[:, 1] * c, p[:, 2]]
D = json.load(open(GR + 'daten_v27.json')); N = json.load(open(GR + 'namen_v27.json')); K = {w['n']: w for w in D['w']}
Z = lade(); S, nb = Z['S'], Z['nb']; M = Z['steinmeer']; o = Z['steinmeer_oase'].astype(int); t = cKDTree(S); n = len(S)
O = {k: fl([w['p']])[0] for k, w in K.items()}; assert abs(np.degrees(np.arctan2(O[34][1], O[34][0])) - 19.7) < .2, 'schon verlegt'
neu_o = np.where(np.isin(o, (17, 34)), 0, o)
for q, px in SCHIEB.items():
    O[q] = dreh([O[q]], grad(px))[0]; k = np.where((S @ O[q]) > np.cos(np.radians(9)))[0]; al = o[t.query(dreh(S[k], -grad(px)))[1]]; neu_o[k[al == q]] = q
assert M[neu_o > 0].all(); m = M & (neu_o == 0)
# Hindernisse: Risse und Vulkane
hind = np.zeros(n); R = np.vstack([fl(c[3]) for c in N['C'] if len(c) > 3 and isinstance(c[3], list) and 'Steinmeer' in c[1]])
R = fl(np.vstack([R, (R[1:] + R[:-1])[np.linalg.norm(R[1:] - R[:-1], axis=1) < .05]])); dr = cKDTree(R).query(S)[0]
V_ = fl([v[0] for v in N['V'] if v[0] and 'im Steinmeer' in v[1]]); dv = cKDTree(V_).query(S)[0]; print(len(V_), 'Vulkane'); sperr = (dr < .012) | (dv < .03)
I = np.repeat(np.arange(n), nb.shape[1]); J = nb.ravel(); ok = J >= 0; I, J = I[ok], J[ok]; ok = (S[I, 0] > -.2) & (S[J, 0] > -.2); I, J = I[ok], J[ok]; dd = np.linalg.norm(S[I] - S[J], axis=1)
def weg(a, b, eig=()):
    er = (m | np.isin(neu_o, eig)) & ~sperr; c = np.where(er, 1., 60.); rand = cKDTree(S[(neu_o > 0) & ~np.isin(neu_o, eig)]).query(S)[0]; c += np.clip(.03 - rand, 0, None) * 60
    i, j = t.query(a)[1], t.query(b)[1]; _, pr = dijkstra(csr_matrix((dd * (c[I] + c[J]) / 2, (I, J)), shape=(n, n)), directed=False, indices=i, return_predecessors=True); l = [j]
    while pr[l[-1]] >= 0: l.append(pr[l[-1]])
    g = S[l[::-1]].copy(); g[0] = a; g[-1] = b; h = [a]; i0 = 0
    while i0 < len(g) - 1:
        k = len(g) - 1
        while k > i0 + 1:
            s = fl(g[i0] + (g[k] - g[i0]) * np.linspace(0, 1, 60)[:, None]); u = t.query(s[1:-1])[1]
            if (er[u] & (rand[u] > .012) | (np.linalg.norm(s[1:-1] - a, axis=1) < .014) | (np.linalg.norm(s[1:-1] - b, axis=1) < .014)).all(): break
            k = max(i0 + 1, k - max(1, (k - i0) // 14))
        h.append(g[k]); i0 = k
    g = np.array(h); x0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(g, axis=0), axis=1))]; x = np.linspace(0, x0[-1], max(14, int(x0[-1] / .012))); g = fl(np.c_[[np.interp(x, x0, g[:, c]) for c in range(3)]].T)
    for _ in range(5): g[1:-1] = (g[:-2] + 2 * g[1:-1] + g[2:]) / 4; g = fl(g)
    g[0] = a; g[-1] = b; return g
V = {k: fl(v) for k, v in D['v'].items()}; SM = D['sm']; alt = {k: v.copy() for k, v in V.items()}; L = lambda v: np.linalg.norm(np.diff(np.array(v), axis=0), axis=1).sum() * 2600
def bei(v, p): return int(np.argmin(np.linalg.norm(v - p, axis=1)))
neu = {}
def setz(k, teile, vor=None, nach=None):
    v = []; i = 0
    if vor is not None: v.append(vor); i = len(vor) - 1
    for q in teile: v.append(q if not v else q[1:])
    j = sum(map(len, v)) - 1
    if nach is not None: v.append(nach[1:])
    v = np.vstack(v); s = m[t.query(v)[1]]; k_ = np.where(s[i:j + 1])[0] + i; neu[k] = (v, [[int(max(i, k_[0] - 1)), int(min(j, k_[-1] + 1))]])
r = V['17-20'][SM['17-20'][0][1]:]; setz('17-20', [weg(O[17], r[0], (17,))], nach=r if len(r) > 1 else None)
v = V['17-45']; i = bei(v, O[8]); setz('17-45', [weg(O[17], v[i], (17,))], nach=v[i:]); neu['17-45'][1][0][1] = SM['17-45'][0][1] + len(neu['17-45'][0]) - len(v)
v = V['17-18']; i = bei(v, O[7]); setz('17-18', [weg(O[17], v[i], (17,))], nach=v[i:])
v = V['34-36']; i = bei(v, O[7]); setz('34-36', [weg(O[34], v[i], (34,))], nach=v[i:])
v = V['34-43']; i = bei(v, O[8]); setz('34-43', [weg(O[34], v[i], (34,))], nach=v[i:])
v = V['27-34']; i = bei(v, O[2]); setz('27-34', [weg(v[i], O[34], (34,))], vor=v[:i + 1])
TO = cKDTree(S[np.isin(neu_o, (17, 34))])   # Wege, denen die Oasen jetzt im Weg liegen; und solche, die bisher um sie herumliefen
for k in SM:
    if k in neu: continue
    i, j = SM[k][0]; d = TO.query(V[k][i:j + 1])[0].min(); da = cKDTree(S[np.isin(o, (17, 34))]).query(V[k][i:j + 1])[0].min()
    if min(d, da) < .03:
        eig = [q for q in map(int, k.split('-')) if q in (1, 15, 28)]; a_, b_ = V[k][i], V[k][j]; setz(k, [weg(a_, b_, eig)], vor=V[k][:i + 1], nach=V[k][j:] if j < len(V[k]) - 1 else None); print('neu gelegt', k, 'Abstand jetzt', round(np.degrees(d), 1), 'bisher', round(np.degrees(da), 1))
def kreuz(VV, smx):
    c = set(); T = {}
    for k in SM: i, j = smx[k][0]; T[k] = VV[k][i:j + 1]
    for a, b in itertools.combinations(T, 2):
        A, B = T[a], T[b]; na = np.cross(A[:-1], A[1:]); nb_ = np.cross(B[:-1], B[1:]); s1 = na @ B[:-1].T; s2 = na @ B[1:].T; s3 = (nb_ @ A[:-1].T).T; s4 = (nb_ @ A[1:].T).T
        for i, j in zip(*np.where((s1 * s2 < 0) & (s3 * s4 < 0) & ((A[:-1] @ B[:-1].T) > .9))):
            if min(np.linalg.norm(A[i] - O[q]) for q in (2, 7, 8, 21, 42, 47, 1, 28, 15)) > .06: c.add((a, b, round(float(A[i][1]), 1), round(float(A[i][2]), 1)))
    return c
c0 = kreuz(alt, SM); sm1 = dict(SM); V1 = dict(V)
for k, (v, s) in neu.items(): V1[k] = v; sm1[k] = s
c1 = kreuz(V1, sm1); print('Kreuzungen vorher', len(c0), 'nachher', len(c1)); print(sorted(c0)); print(sorted(c1))
# Wind wie in sandmeer5.py
y = open(WY).read(); s5 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sandmeer5.py')).read(); a = s5.index('WK=('); b = s5.index('OA_=(1,15'); Kl = np.load(W_ + '/globus/gelaende/klima.npz')
def wind(DD, k):
    ns = dict(np=np, D=DD, U=Kl['U'], tq=cKDTree(Kl['Q']), SEE=[], re=re, y=y); exec(s5[a:b], ns); r = []
    for q in (0, 1): t_ = ns['fahrt'](k, q); r.append([round(float(1 / np.mean(1 / t_[[9, 10, 11, 0]])), 2), round(float(1 / np.mean(1 / t_[[3, 4, 5, 6]])), 2), round(float(1 / np.mean(1 / np.r_[t_[[1, 2]], t_[[7, 8]]])), 2)])
    return r
r4 = lambda v: [[round(float(x), 4) for x in p] for p in v]; rd = lambda x: int(round(x, -1)); print('Probe Wind 34-43 alt', wind(D, '34-43'))
for k, (v, s) in neu.items(): D['v'][k] = r4(v); D['sm'][k] = s
for k, (v, s) in neu.items():
    z = re.search(rf'^  {k}: .*$', y, re.M).group(0); ab = eval(re.sub(r'([a-z_]+)', r"'\1'", re.search(r'abschnitte: (\[\[.*?\]\])', z).group(1))); al = [x[0] for x in ab]; q = [i for i, x in enumerate(ab) if x[1] == 'steinmeer'][0]; i, j = s[0]; A, B = map(int, k.split('-'))
    ab[q][0] = rd(L(v[i:j + 1]))
    if A in (17, 34) and q > 0: ab[q - 1][0] = max(40, rd(L(v[:i + 1])))
    if B == 34 and q < len(ab) - 1: ab[-1][0] = max(40, rd(L(v[j:])))
    dk = sum(x[0] for x in ab[:q + 1]) - sum(al[:q + 1]); z2 = re.sub(r'abschnitte: \[\[.*?\]\]', 'abschnitte: [' + ', '.join('[' + ', '.join(map(str, x)) + ']' for x in ab) + ']', z); z2 = re.sub(r'km: \d+', f'km: {sum(x[0] for x in ab)}', z2, count=1)
    g = re.search(r'paesse: (\[\[.*?\]\])', z)
    if g: z2 = z2.replace(g.group(0), 'paesse: ' + str([[p[0] + (dk if p[0] >= sum(al[:q + 1]) else 0), p[1]] for p in eval(g.group(1))]))
    z2 = re.sub(r'wind: \[\[.*?\]\]', f'wind: {wind(D, k)}', z2); y = y.replace(z, z2); print(z[:230]); print(z2[:230]); print()
for q in SCHIEB: K[q]['p'] = r4([O[q]])[0]; K[q]['h'] = f'{round(float(np.degrees(np.arcsin(O[q][1]))))}° hoch im Osten'; print(q, K[q]['p'], K[q]['h'])
if '--schreiben' not in sys.argv: sys.exit()
json.dump(D, open(GR + 'daten_v27.json', 'w'), ensure_ascii=False); open(WY, 'w').write(y)
# Bilder: altes Oasenbild herausheben, Stein von links und rechts darüber, am neuen Platz einsetzen
def maske(q, H, B, weit):
    la, lo = np.meshgrid(90 - (np.arange(H) + .5) / H * 180, (np.arange(B) + .5) / B * 360 - 180, indexing='ij'); f = np.zeros((H, B), bool); k = (abs(la) < 20) & (lo > 8) & (lo < 34); p, l = np.radians(la[k]), np.radians(lo[k])
    i = t.query(np.c_[np.cos(p) * np.cos(l), np.cos(p) * np.sin(l), np.sin(p)])[1]; f[k] = o[i] == q; stein = np.zeros((H, B), bool); stein[k] = M[i]; f = binary_dilation(f, iterations=weit) & stein; kern = np.zeros((H, B), bool); kern[k] = o[i] == q; land = np.zeros((H, B), bool); land[k] = ~M[i]; g = f & (kern | ~binary_dilation(land, iterations=weit * 2)); return gaussian_filter(g.astype(float), weit / 4), f
def bild(pfad, nur=(34, 17), **kw):
    im = np.array(Image.open(pfad).convert('RGB')).astype(float); H, B = im.shape[:2]; f = B // 2048; e = im.copy(); ein = []
    for q, px in SCHIEB.items():
        if q not in nur: continue
        s = px * B // 4096; w, h_ = maske(q, H, B, 8 * f); ein.append((np.roll(im, -s, 1), np.roll(w, -s, 1)[..., None])); x = np.where(h_.any(0))[0]; mi = (x[0] + x[-1]) / 2; br = x[-1] - x[0]
        gross = np.clip(gaussian_filter(binary_dilation(h_, iterations=2 * f).astype(float), f) * 1.6, 0, 1)[..., None]
        if q == 34: links, rechts = np.roll(im, round(9.2 / 360 * B), 1), np.roll(im, -round(5.2 / 360 * B), 1)
        else: links = rechts = np.roll(im, round(13.5 / 360 * B), 1)
        ue = np.clip((np.arange(B) - mi - .15 * br) / (.2 * br) + .5, 0, 1)[None, :, None]; e = e * (1 - gross) + (links * (1 - ue) + rechts * ue) * gross
    for b_, w in ein: e = e * (1 - w) + b_ * w
    Image.fromarray(np.clip(e, 0, 255).round().astype('uint8')).save(pfad, **kw)
for f in ('karte', 'vegetation', 'zonen', 'barrieren'): bild(f'{W_}/globus/{f}.jpg', quality=90)
for f in sorted(os.listdir(W_ + '/globus/jahr')):
    if f.startswith('t_'): bild(f'{W_}/globus/jahr/{f}', (17,), quality=78)
