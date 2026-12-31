#!/usr/bin/env python3
"""Baut den Globus: setzt wege.yaml, reisefuehrer.yaml, handel.yaml, wasser.yaml und markt.yaml (daten/atlas/de/) in
globus/daten.json und globus/namen.json ein und übernimmt das Ergebnis nach daten/atlas/de/globus.yaml (für den Atlas).

    python3 tools/globus.py            danach make atlas

Ausgangspunkt sind immer die Fassungen in Kilometern in daten/atlas/de/grundlage/ (daten_v27.json, namen_v27.json):
Lage der Kulissen, Linien der Wege, Steckbriefe, Namen. Steckbriefe und Namen ändert man dort."""
import math, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reise as R
WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATEN, ZIEL = os.path.join(WURZEL, 'daten', 'atlas', 'de'), os.path.join(WURZEL, 'globus')
lies = lambda *p: open(os.path.join(DATEN, *p), encoding='utf-8')
D = json.load(lies('grundlage', 'daten_v27.json')); N = json.load(lies('grundlage', 'namen_v27.json')); G = R.M['groesse'] / R.M['meile_km']
GEL = dict(kultur='Kulturland', steppe='Steppe', wald='Wald', urwald='Dschungel', gebirge='Gebirge', geroell='Geröll', wueste='Wüste', lava='Lavagestein', tundra='Tundra', sumpf='Sumpf', eis='Eis', gang='Tunnel unter den Bergen', steinmeer='Steinmeer', fluss='Fluss', unterfluss='unter der Erde')
ST = dict(strasse='gute Straße', landstrasse='Landstraße', schotter='Schotterpiste', pfad='schlecht ausgeschilderter Pfad', weglos='kein Weg', hinab='flussabwärts')
def zeit(t):  # wie dauer(), aber in Ziffern
    if t < 1.5: return f'{round(t * 24)} Stunden'
    if t < 13: return f'{round(t)} Tage'
    if t < 75: return f'{round(t / 7)} Wochen'
    h = round(t / 30.4 * 2); return f'{h // 2}{"½" if h % 2 else ""} Monate'
z_ = lambda n: f'{n:,}'.replace(',', '.')
for i, l in enumerate(D['e']):
    a = i + 1
    for e in l:
        b = e[0]; k = f'{min(a, b)}-{max(a, b)}'; w = R.WEGE[k]
        if (a, b) == (46, 48): e[1] = 'Du steigst nach Südwesten hinab zum Trockenfluss'
        if (a, b) == (48, 46): e[1] = 'Du steigst nach Nordosten hinauf zu den Westerbergen'
        T = [x for x in R.teile(a, b)]; m = []
        for x in T:
            q = x[3].replace(' oder Pferd', '').replace(' oder Esel', '')
            if q not in m: m.append(q)
        e[3] = R.meilen(a, b); e += [zeit(R.tage(a, b)), [[R.rund(x[0] / R.M['meile_km']), GEL[x[1]], ST.get(x[2], ''), x[3]] for x in T] if w['art'] in ('land', 'kanu', 'schlitten') else [], m]
        if w.get('wind'): e.append([('wegen Eis geschlossen' if R.zu(a, b, i) else zeit(R.tage(a, b, None, i))) for i in (0, 1, 2)])
        if w.get('eis'): e.append([zeit(R.tage(a, b, None, i)) + (' mit dem Schlitten auf dem Eis' if R.gefroren(a, b, i) else ' mit dem Boot' if i < 2 else '') for i in (0, 1, 2)])
        if a == 8 and b == 7: e[1] = 'Du fährst mit dem Segelwagen über das Steinmeer nach Steinhafen'
        if k in ('17-18', '34-36') and 'Steinhafen' not in e[1]: e[1] = e[1].replace('über das Steinmeer', 'über das Steinmeer und Steinhafen')
        n = D['n'][k]
        if k == '46-48': n[2] = ''
        if w['art'] == 'ueberfahrt': n[0], n[1], n[2] = 'Überfahrt', 1, 'Mit dem Segelschiff vom Hafen zur Insel.'
# Handelsrouten: eigene Ebene, keine Lesewege
import yaml
# Tunnel (Gelände „gang“ in wege.yaml): das Stück der gezeichneten Linie, anteilig nach der Länge; derselbe Tunnel nur einmal
D['tu'] = []
for k, w in R.WEGE.items():
    ab = w.get('abschnitte') or []
    if k not in D['v'] or not any(x[1] == 'gang' for x in ab): continue
    v = D['v'][k]; L = [0]
    for p, q in zip(v, v[1:]): L.append(L[-1] + math.dist(p, q))
    summe = sum(x[0] for x in ab); los = 0
    for x in ab:
        u, o = los / summe * L[-1], (los + x[0]) / summe * L[-1]; los += x[0]
        if x[1] != 'gang': continue
        def punkt(s):
            i = max(1, next((j for j, l in enumerate(L) if l >= s - 1e-9), len(L) - 1)); f = (s - L[i - 1]) / ((L[i] - L[i - 1]) or 1)
            return [round(a + (b - a) * f, 4) for a, b in zip(v[i - 1], v[i])]
        t = [punkt(u)] + [p for p, l in zip(v, L) if u < l < o] + [punkt(o)]
        if not any(min(math.dist(t[0], e), math.dist(t[-1], e)) < .003 for g in D['tu'] for e in (g[0], g[-1])): D['tu'].append(t)
R.WEGE.update(yaml.safe_load(lies('handel.yaml'))['handel']); D['hr'] = {}
for k, v in D.pop('hv').items():
    a, b = map(int, k.split('-')); w = R.WEGE[k]; D['v']['h' + k] = v
    z = lambda p, q: [zeit(R.tage(p, q))] + [('wegen Eis geschlossen' if R.zu(p, q, i) else zeit(R.tage(p, q, None, i))) for i in (0, 1, 2)]
    D['hr']['h' + k] = [a, b, R.meilen(a, b), 1 if w['linie'] in (True, 'ja') else 0, z(a, b), z(b, a), w['notiz']]
def bogen(P):  # Strömung: glatte Linie durch die Stützpunkte, auf der Kugel
    P = [[math.cos(math.radians(b)) * math.cos(math.radians(l)), math.cos(math.radians(b)) * math.sin(math.radians(l)), math.sin(math.radians(b))] for l, b in P]; P = [P[0]] + P + [P[-1]]; o = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for i in range(8): t = i / 8; o.append([.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3) for p, q, r, s in zip(a, b, c, d)])
    return [[round(x / math.hypot(*p), 4) for x in p] for p in o + [P[-1]]]
SM = yaml.safe_load(lies('stroemungen.yaml')); D['mg'] = [bogen([p, p])[0] for p in SM.pop('mahlgaenge')]
D['st'] = [[a, bogen(l)] for a, L in enumerate(SM.values()) for l in L]  # 0 Kreisel, 1 warm, 2 kalt, 3 übrige
SB = {}  # Bootsreise 42-15 entfaellt: 42 liegt seit 28.12. selbst am Schluckloch
for (a, b), tx in SB.items():
    km, t, T = R.stromab(a, b); D['e'][a - 1].append([b, tx, 1, R.rund(km / R.M['meile_km']), zeit(t), [], ['Boot', 'Segelwagen']])
    k = f'{min(a, b)}-{max(a, b)}'; D['n'][k][2] = f'Von {a} nach {b} geht es auch mit dem Boot, den Fluss hinab bis vor den Wasserfall, dann mit dem Segelwagen: {z_(R.rund(km / R.M["meile_km"]))} Meilen, {zeit(t)}. Zurück geht das nicht, die Strömung ist zu stark.'
PA = json.load(lies('grundlage/paesse.json'))  # Schnee auf den Paessen, gerechnet mit globus/gelaende/jahreszeiten.py
D['pa'] = [[p, z_(h), z, k] for k, l in PA.items() for p, h, z in l]
import yaml, math
WA = yaml.safe_load(lies('wasser.yaml')); MK = yaml.safe_load(lies('markt.yaml')); SG = yaml.safe_load(lies('sagen.yaml')) or {}
N['X'] = [[[round(math.cos(math.radians(b)) * math.cos(math.radians(l)), 4), round(math.cos(math.radians(b)) * math.sin(math.radians(l)), 4), round(math.sin(math.radians(b)), 4)], t, ''] for _, b, l, _, _, t in WA['faelle']]
for w in D['w']:
    w['wa'] = WA['kulissen'][w['n']]
    s_, ew, li, br = MK[w['n']]; w['mg'] = s_
    w['si'] = {5: 'Großstadt', 4: 'Stadt', 3: 'Kleinstadt', 2: 'Dorf', 1: 'Weiler' if ew > 10 else 'einzelnes Haus' if ew < 6 else 'sieben Häuser'}[s_] + (', ' if ew < 10 else ', rund ') + f'{ew:,}'.replace(',', '.') + ' Leute'
    w['ha'] = 'Liefert ' + li + '. Braucht ' + br + '.'
    if w.get('j'): w['j'][1] = w['j'][1].replace(', je zwei Erdentage lang', '')
    if w.get('j') and w['j'][0] == 'Das Meer':  # Fuss statt Meter, eine Flut am Tag, Watt
        w['j'][1] = re.sub(r'Ebbe und Flut (\d) m', lambda m: f'einmal am Tag Ebbe und Flut, {round(int(m[1]) / .3048)} Fuß' + (f'; bei Ebbe Watt, bis {WA["watt"][w["n"]]} Meilen breit' if w['n'] in WA['watt'] else ''), w['j'][1])
    if w['n'] in R.O: w['be'] = R.absaetze(w['n'])
    if w['n'] in SG: w['sg'] = [SG[w['n']]['thema'][0].upper() + SG[w['n']]['thema'][1:]] + SG[w['n']]['text'].strip().split('\n\n')  # Ursprungssage: Titel, Absätze
def um(s):
    f2 = lambda m: (lambda v: (f'{v / 1e6:.1f}'.replace('.', ',') + ' Mio.' if v >= 1e6 else z_(int(round(v, 2 - len(str(int(v))))) if v >= 10 else max(1, round(v)))) + ' Quadratmeilen')(float(m.group(1).replace('.', '').replace(',', '.')) * (1e6 if m.group(2) else 1) * G * G)
    s = re.sub(r'([\d.,]*\d)( Mio\.)? km²', f2, s)
    return re.sub(r'([\d.]*\d) km\b', lambda m: z_(R.rund(float(m.group(1).replace('.', '')) * G)) + ' Meilen', s)
for g, l in N.items():
    if isinstance(l, list) and g != 'X':
        for x in l:
            if isinstance(x, list) and len(x) > 1 and isinstance(x[1], str): x[1] = um(x[1])
for v in D['n'].values():  # Staedtenamen ohne Artikel (Jan, 28.12., 22:34)
    v[2] = v[2].replace('Über den Steinhafen', 'Über Steinhafen').replace('zum Steinhafen', 'nach Steinhafen').replace('Über den Kautschukmarkt', 'Über Kautschukmarkt')
for w in D['w']: w['wa'] = w['wa'].replace('8 Der Kautschukmarkt', '8 Kautschukmarkt')
json.dump(D, open(os.path.join(ZIEL, 'daten.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); json.dump(N, open(os.path.join(ZIEL, 'namen.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
subprocess.run([sys.executable, os.path.join(WURZEL, 'tools', 'atlas_globus.py'), ZIEL], check=True)
