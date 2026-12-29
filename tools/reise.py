#!/usr/bin/env python3
"""Reisen auf dem Mond: rechnet Entfernungen und Reisezeiten aus daten/atlas/de/wege.yaml
und setzt sie in die Ortsbeschreibungen (reisefuehrer.yaml) ein.

  python3 tools/reise.py                  alle Ortsbeschreibungen, mit Prüfung
  python3 tools/reise.py 46               nur diesen Ort
  python3 tools/reise.py weg 46-47        einen Weg von beiden Seiten, als Rohstoff zum Schreiben
  python3 tools/reise.py tabelle          alle Wege mit Meilen und Reisezeit
  python3 tools/reise.py --groesse 0.8 …  zum Ausprobieren: Mond um 20 % kleiner

Platzhalter in reisefuehrer.yaml (der eigene Ort ist immer der Ausgangspunkt, genannt wird nur das Ziel):
  {meilen 47}  {dauer 47}  {tage 47}  {rueck 47} (Dauer der Gegenrichtung)  {pass 47} (höchster Pass)
  {nord 28} {sued 28} {flaute 28} (Dauer im Nordwinter, im Nordsommer, in den Wochen dazwischen)
  {stromab 15} (Dauer der Bootsreise, die es nur flussabwärts gibt)
  {meilen 47 wald} (nur dieses Gelände)  {dauer 47 wald}  {hoehe} (Höhe des Ortes)
"""
import os, re, sys, yaml

HIER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'daten', 'atlas', 'de')
lade = lambda f: yaml.safe_load(open(os.path.join(HIER, f), encoding='utf-8'))
W = lade('wege.yaml'); O = lade('reisefuehrer.yaml')
M, TEMPO, WEGE = W['makro'], W['tempo'], W['wege']
arg = sys.argv[1:]
if '--groesse' in arg:
    i = arg.index('--groesse'); M['groesse'] = float(arg[i + 1]); del arg[i:i + 2]

# ---------- Zahlwörter ----------
E = 'null ein zwei drei vier fünf sechs sieben acht neun zehn elf zwölf dreizehn vierzehn fünfzehn sechzehn siebzehn achtzehn neunzehn'.split()
Z = '- - zwanzig dreißig vierzig fünfzig sechzig siebzig achtzig neunzig'.split()

def wort(n, allein=False):
    n = int(n)
    if n < 20: return 'eins' if allein and n == 1 else E[n]
    if n < 100: return (E[n % 10] + 'und' if n % 10 else '') + Z[n // 10]
    if n < 1000 or (1100 <= n < 2000 and n % 100 == 0 and n != 1000):
        h = n // 100; return ('' if h == 1 else E[h] if h < 20 else wort(h)) + 'hundert' + (wort(n % 100) if n % 100 else '')
    t = n // 1000; return ('' if t == 1 else wort(t)) + 'tausend' + (wort(n % 1000) if n % 1000 else '')

def rund(x):  # auf eine Zahl, die jemand sagen würde
    s = 10 if x < 200 else 50 if x < 1000 else 100
    return max(10, int(round(x / s)) * s)

# ---------- Rechnen ----------
def weg(a, b):
    k = f'{min(a, b)}-{max(a, b)}'
    if k not in WEGE: raise SystemExit(f'Es gibt keinen Weg {k}.')
    return k, WEGE[k], a < b

def zu(a, b, zeit):
    """Häfen, die in dieser Jahreszeit (0 Nordwinter, 1 Nordsommer) wegen Eis geschlossen sind"""
    if weg(a, b)[1]['art'] not in ('see', 'ueberfahrt') or zeit not in (0, 1): return []
    return [n for n in (a, b) if W['haefen_zu'].get(n, ['', 0])[1] >= 3 and W['haefen_zu'][n][0] == ('Nordwinter', 'Nordsommer')[zeit]]

def gefroren(a, b, zeit):
    """Ist der Fluss auf diesem Weg in dieser Jahreszeit (0 Nordwinter, 1 Nordsommer) zugefroren?"""
    e = weg(a, b)[1].get('eis'); return bool(e) and zeit in (0, 1) and e[0] == ('Nordwinter', 'Nordsommer')[zeit]

def wind(a, b, zeit=None):
    """Wie schnell Segelwagen und Segelschiffe vorankommen, 1 = Tempo aus der Tabelle. zeit: 0 Nordwinter, 1 Nordsommer, 2 Übergang, None Jahresmittel"""
    k, w, hin = weg(a, b); f = w.get('wind')
    if not f: return 1
    f = f[0 if hin else 1]
    if zeit is None and (zu(a, b, 0) or zu(a, b, 1)): zeit = 2 if zu(a, b, 0) and zu(a, b, 1) else 1 if zu(a, b, 0) else 0  # nur die offene Zeit zählt
    return 2 / (1 / f[0] + 1 / f[1]) if zeit is None else f[zeit]

def teile(a, b, zeit=None):
    """Abschnitte in Reiserichtung: km, Gelände, Weg, Verkehrsmittel, Tage"""
    k, w, hin = weg(a, b); r = []
    for km, ge, st in (w['abschnitte'] if hin else w['abschnitte'][::-1]):
        if not hin: st = {'hinab': 'hinauf', 'hinauf': 'hinab'}.get(st, st)
        if ge == 'fluss' and gefroren(a, b, zeit): st = 'eis'
        mittel, tempo = TEMPO[ge][st]
        if ge in ('steinmeer', 'see', 'ueberfahrt'): tempo *= wind(a, b, zeit)
        r.append([km * M['groesse'], ge, st, mittel, km * M['groesse'] / tempo * M['zeit']])
    return r

def tage(a, b, nur=None, zeit=None):
    k, w, _ = weg(a, b); t = sum(x[4] for x in teile(a, b, zeit) if nur in (None, x[1]))
    if nur is None: t += (w.get('auf', 0) if a < b else w.get('ab', 0)) / M['hoehenmeter_je_tag'] * M['zeit']  # nur der Anstieg kostet Zeit
    return t if w['art'] in ('see', 'ueberfahrt') else t * M['ruhetage']

def stromab(a, b):
    """Reise mit dem Boot, die es nur in dieser Richtung gibt: (km, Tage, Abschnitte) oder None"""
    s = weg(a, b)[1].get('stromab')
    if not s or s['von'] != a: return None
    T = [[km * M['groesse'], ge, st, TEMPO[ge][st][0], km * M['groesse'] / TEMPO[ge][st][1] * M['zeit']] for km, ge, st in s['abschnitte']]
    return sum(x[0] for x in T), sum(x[4] for x in T) * M['ruhetage'], T

def meilen(a, b, nur=None):
    return rund(sum(x[0] for x in teile(a, b) if nur in (None, x[1])) / M['meile_km'])

def dauer(t, nur_tage=False):
    if t < 1.5: return f'{wort(round(t * 24))} Stunden'
    if nur_tage: return f'{wort(round(t) if t < 13 else round(t / 5) * 5)} Tage'
    if t < 13: return f'{wort(round(t))} Tage'
    if t < 75: return f'{wort(round(t / 7))} Wochen'
    h = round(t / 30.4 * 2); return f'{wort(h // 2)}{"einhalb" if h % 2 else ""} Monate'

def fuss(m): return wort(round(m / M['fuss_m'] / 500) * 500)

def setze(ort, text):
    da = set()
    def f(m):
        x = m.group(1).split(); was = x[0]
        if was == 'hoehe': return fuss(O[ort]['hoehe_m'])
        z = int(x[1]); nur = x[2] if len(x) > 2 else None; da.add(z)
        if was == 'meilen': return wort(meilen(ort, z, nur))
        if was == 'dauer': return dauer(tage(ort, z, nur))
        if was == 'tage': return dauer(tage(ort, z, nur), True)
        if was == 'rueck': return dauer(tage(z, ort, nur))
        if was in ('nord', 'sued', 'flaute'): return dauer(tage(ort, z, nur, ('nord', 'sued', 'flaute').index(was)))
        if was == 'stromab': return dauer(stromab(ort, z)[1])
        if was == 'pass': return fuss(max(p[1] for p in weg(ort, z)[1]['paesse']))
        raise SystemExit(f'Unbekannter Platzhalter: {m.group(0)}')
    t = re.sub(r'\{([^}]+)\}', f, text.strip())
    t = re.sub(r'\b((?:[Ii]n|[Nn]ach|[Ss]eit|[Vv]on) (?:[a-zäöüß]+ ?)(?:zwanzig|dreißig)?)(Tage|Monate)\b(?!n)', r'\1\2n', t)  # in fünf Tagen
    t = re.sub(r'(^|(?<!\d)[.!?] )([a-zäöü])', lambda m: m.group(1) + m.group(2).upper(), t)  # Satzanfang
    return t, da

def absaetze(ort):
    """Fertiger Reiseführertext als Liste von Absätzen: Beschreibung, Sehenswert, Baukunst, Kultur und Sport, Verkehrsanbindung.
    Die Verkehrsanbindung beginnt mit dem ersten Absatz, der eine Entfernung nennt ({meilen …})."""
    roh = re.split(r'\n\s*\n', O[ort]['text'].strip())
    a = setze(ort, O[ort]['text'])[0].split('\n\n')
    k = next(i for i, p in enumerate(roh) if '{meilen' in p)
    if len(a) != len(roh): raise SystemExit('%d: Absätze gehen beim Einsetzen verloren' % ort)
    return a[:k] + [t + ': ' + setze(ort, O[ort][s])[0] for t, s in (('Sehenswert', 'sehenswert'), ('Baukunst', 'baukunst'), ('Kultur und Sport', 'kultur')) if O[ort].get(s)] + ['Verkehrsanbindung: ' + a[k]] + a[k + 1:]

nachbarn = lambda n: {int(y) for k in WEGE for x in [k.split('-')] if str(n) in x for y in x if y != str(n)}

# ---------- Ausgabe ----------
def ort(n):
    t, da = setze(n, O[n]['text']); fehlt = nachbarn(n) - da
    print(f'## {n} {O[n]["name"]}\n\n{t}\n')
    if fehlt: print(f'!! nicht erwähnt: {sorted(fehlt)}\n')

def zeige(k):
    a, b = map(int, k.split('-'))
    for x, y in ((a, b), (b, a)):
        print(f'{x} → {y}: {meilen(x, y)} Meilen, {dauer(tage(x, y))} ({tage(x, y):.0f} Tage)')
        for km, ge, st, mi, t in teile(x, y): print(f'   {rund(km / M["meile_km"]):5} Meilen  {ge:12} {st:12} {mi:28} {t:5.1f} Tage')
    if weg(a, b)[1].get('eis'):
        i = 0 if gefroren(a, b, 0) else 1; print(f'{a} ↔ {b}: im {("Nordwinter", "Nordsommer")[i]} zugefroren, mit dem Schlitten {dauer(tage(a, b, None, i))}')
    if weg(a, b)[1].get('wind'):
        for x, y in ((a, b), (b, a)): print(f'{x} → {y}: ' + ', '.join(f'{n} ' + (f'geschlossen (Eis vor {zu(x, y, i)})' if zu(x, y, i) else dauer(tage(x, y, None, i))) for i, n in enumerate(('Nordwinter', 'Nordsommer', 'Übergangszeit'))))
    for x, y in ((a, b), (b, a)):
        s = stromab(x, y)
        if s: print(f'{x} → {y} mit dem Boot, nur stromab: {rund(s[0] / M["meile_km"])} Meilen, {dauer(s[1])}')
    w = weg(a, b)[1]
    if w.get('paesse'): print('   Pässe:', ', '.join(f'{fuss(p[1])} Fuß' for p in w['paesse']))
    if w.get('notiz'): print('   Notiz:', w['notiz'])

if __name__ == '__main__':
    if not arg:
        for n in sorted(O): ort(n)
    elif arg[0] == 'weg': zeige(arg[1])
    elif arg[0] == 'tabelle':
        for k, w in WEGE.items():
            a, b = map(int, k.split('-')); h, r = dauer(tage(a, b)), dauer(tage(b, a))
            print(f'{k:6} {w["art"]:10} {meilen(a, b):5} Meilen  {h}' + ('' if h == r else f'  (zurück {r})'))
    else: ort(int(arg[0]))
