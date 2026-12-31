"""Kreiselmeer (Jan, 31.12.2026): Seeweg und Handelsroute 14-33 entfallen, 14-55 und 30-59 fahren außen um Pentanesien.
Ändert daten/atlas/de/grundlage/daten_v27.json und die Strecken in wege.yaml und handel.yaml. Einmal ausgeführt."""
import json, math, re
G = 'daten/atlas/de/grundlage/daten_v27.json'; roh = open(G, encoding='utf-8').read(); D = json.loads(roh)
v = lambda lo, la: (math.cos(math.radians(la)) * math.cos(math.radians(lo)), math.cos(math.radians(la)) * math.sin(math.radians(lo)), math.sin(math.radians(la)))
def norm(p): n = math.hypot(*p); return [round(x / n, 4) for x in p]
def kurve(P):
    P = [P[0]] + P + [P[-1]]; o = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for i in range(8):
            t = i / 8; o.append(norm([.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3) for p, q, r, s in zip(a, b, c, d)]))
    return o + [norm(P[-1])]
lang = lambda L: sum(math.dist(a, b) for a, b in zip(L, L[1:])) * 2600
for a, b in ((14, 33), (33, 14)): D['e'][a - 1] = [e for e in D['e'][a - 1] if e[0] != b]
for t in ('n', 'v', 'hv'): D[t].pop('14-33')
W = open('daten/atlas/de/wege.yaml', encoding='utf-8').read(); H = open('daten/atlas/de/handel.yaml', encoding='utf-8').read()
W = re.sub(r'  14-33: .*\n', '', W).replace('Alle 132 Wege', 'Alle 131 Wege'); H = re.sub(r'  14-33: .*\n', '', H).replace('den 132 Wegen', 'den 131 Wegen')
NEU = {'14-55': [(205, -5), (203, -14), (198, -25), (188, -30.5), (170, -31), (158, -27.5), (149, -22), (142, -26), (138, -33)],
       '30-59': [(215.5, -39.5), (206, -36), (188, -33), (170, -31), (158, -27.5), (149, -21), (146, -12), (142.5, -3)]}
for k, p in NEU.items():
    alt = D['v'][k]; neu = kurve([alt[0]] + [v(*q) for q in p] + [alt[-1]]); f = lang(neu) / lang(alt); D['v'][k] = neu
    km = int(re.search(rf'  {k}: {{art: \w+, km: (\d+)', W)[1]); n = round(km * f / 100) * 100
    z = re.search(rf'  {k}: .*\n', W)[0]; W = W.replace(z, z.replace(str(km), str(n))); print(k, km, '->', n)
    a, b = map(int, k.split('-'))
    for x, y in ((a, b), (b, a)):
        for e in D['e'][x - 1]:
            if e[0] == y: e[3] = n
open(G, 'w', encoding='utf-8').write(json.dumps(D, ensure_ascii=False, separators=(', ', ': ') if '"w": ' in roh[:20] else (',', ':')))
open('daten/atlas/de/wege.yaml', 'w', encoding='utf-8').write(W); open('daten/atlas/de/handel.yaml', 'w', encoding='utf-8').write(H)
