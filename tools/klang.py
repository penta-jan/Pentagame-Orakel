"""Baut die Klang-App: klang/index.html aus klang/vorlage.html + Texten aus daten/{de,en}/*.yaml,
dazu den Adventskalender klang/advent.html aus klang/advent-vorlage.html.

Nach jeder neuen Fassung in klang/sw.js die VERSION hochzählen, damit installierte Apps aktualisieren.
"""
import json, os
from praeambel import WURZEL, daten

SPRACHEN = ['de', 'en']
EL = ['Holz', 'Feuer', 'Erde', 'Metall', 'Wasser']


def clean(s):
    """LaTeX-Auszeichnung der kurzen Texte in Klartext für die App."""
    s = (s.replace('\\-', '').replace('~', ' ').replace('---', '—').replace('--', '–')
         .replace('\\,', ' '))
    assert '\\' not in s and '{' not in s, s
    return s.strip()


def sprache(sp):
    T = daten('tripel', sp); P = daten('paare', sp); W = daten('wendungen', sp)
    E = daten('elemente', sp); R = daten('richtungen', sp)
    tr = []
    for n in sorted(T, key=int):
        t = T[n]
        tr.append(dict(n=int(n), el=list(t['elemente']), wr=t['wendung'], wn=clean(W[t['wendung']]['name']),
                       **{k: clean(t[k]) for k in ['titel', 'urteil', 'bild', 'sinn', 'gemuet', 'licht', 'schatten']}))
    pa = {k: {f: clean(p[f]) for f in ['titel', 'urteil', 'sinn', 'gemuet', 'licht', 'schatten']} for k, p in P.items()}
    assert len(tr) == 60 and len(pa) == 20
    return dict(tripel=tr, paare=pa, namen={e: clean(E[e]['name']) for e in EL},
                richt={str(k): clean(R[k]['name']) for k in R})


def schreibe(vorlage, ziel, daten):
    v = open(os.path.join(k, vorlage), encoding='utf-8').read()
    assert '__DATA__' in v
    open(os.path.join(k, ziel), 'w', encoding='utf-8').write(v.replace('__DATA__', json.dumps(daten, ensure_ascii=False)))
    print('klang/' + ziel + ' geschrieben')


S = {sp: sprache(sp) for sp in SPRACHEN}
k = os.path.join(WURZEL, 'klang')
schreibe('vorlage.html', 'index.html', S)
# Adventskalender: nur Nummer, Farben und Titel der Tripel
schreibe('advent-vorlage.html', 'advent.html', dict(
    tripel=[dict(n=t['n'], el=t['el'], titel={sp: S[sp]['tripel'][i]['titel'] for sp in SPRACHEN})
            for i, t in enumerate(S['de']['tripel'])],
    namen={sp: S[sp]['namen'] for sp in SPRACHEN}))
