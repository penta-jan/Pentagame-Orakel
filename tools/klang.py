"""Baut die Klang-App: klang/index.html aus klang/vorlage.html + Texten aus daten/{de,en}/*.yaml.
Der Adventskalender ist Teil der App (#advent); klang/advent.html leitet nur dorthin weiter.

Die VERSION in klang/sw.js setzt das Skript selbst: ein Prüfwert über alle Dateien der App. Ändert sich ein
Text, ändert sich die VERSION, und installierte Apps holen sich die neue Fassung.
"""
import hashlib, json, os, re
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


def versionieren():
    """VERSION in sw.js = Prüfwert über alle Dateien, die der Service Worker zwischenspeichert."""
    sw = os.path.join(k, 'sw.js')
    t = open(sw, encoding='utf-8').read()
    dateien = re.search(r"const FILES=\[(.*?)\];", t).group(1)
    h = hashlib.sha1()
    for f in re.findall(r"'([^']+)'", dateien):
        if f != './':
            h.update(open(os.path.join(k, f), 'rb').read())
    neu = re.sub(r"const VERSION='[^']*';", "const VERSION='klang-%s';" % h.hexdigest()[:10], t)
    if neu != t:
        open(sw, 'w', encoding='utf-8').write(neu)
    print('klang/sw.js: ' + re.search(r"const VERSION='([^']*)'", neu).group(1))


versionieren()
