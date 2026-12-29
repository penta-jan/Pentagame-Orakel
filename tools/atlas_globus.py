"""Übernimmt die Angaben des Artefakts „Globus von Pentagonien“ ins Repository:
daten/atlas/de/globus.yaml (Steckbriefe, Wege, Handelsrouten, Namen) aus daten.json und namen.json des Globus.

    python3 tools/atlas_globus.py globus      (macht tools/globus.py mit)

globus.yaml nicht von Hand ändern; Quelle sind globus/daten.json und namen.json.
"""
import json, math, os, sys, yaml

ZIEL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'daten', 'atlas', 'de', 'globus.yaml')
D, N = (json.load(open(os.path.join(sys.argv[1], f), encoding='utf-8')) for f in ('daten.json', 'namen.json'))
FELD = [('schauplatz', 'x'), ('siedlung', 'si'), ('handel', 'ha'), ('bild', 'ti'), ('lage', 'o'), ('umgebung', 'u'), ('wasser', 'wa'),
        ('zone', 'z'), ('planet', 'h'), ('pflanzen', 'fl'), ('tiere', 'fa'), ('art', 'a'), ('klima', 'k')]
ART = {'G': 'gebirge', 'P': 'gipfel', 'V': 'vulkane', 'F': 'fluesse', 'S': 'seen', 'M': 'meere', 'I': 'inseln', 'W': 'waelder', 'T': 'steppen', 'X': 'faelle'}

def ort(p):
    r = math.sqrt(sum(x * x for x in p))
    return [round(math.degrees(math.atan2(p[1], p[0])), 1), round(math.degrees(math.asin(p[2] / r)), 1)]

orte = {}
for w, wege in zip(D['w'], D['e']):
    o = {'name': w['t'], 'ort': ort(w['p'])}
    o.update({k: w[v] for k, v in FELD if w.get(v)})
    if w.get('j'): o['gezeiten' if 'Meer' in w['j'][0] else 'jahreslauf'] = [w['j'][0], w['j'][1]]
    o['land'] = w['r'] + '; ' + w['b']
    o['wetter'] = '%s, %s mm Regen im Jahr' % (w['c'], '{:,}'.format(w['m']).replace(',', '.'))
    o['wege'] = [dict(ziel=e[0], text=e[1], meilen=e[3], dauer=e[4], mittel=e[6], **({'jahreszeiten': e[7]} if len(e) > 7 else {})) for e in wege]
    orte[w['n']] = o
handel = [dict(von=h[0], nach=h[1], meilen=h[2], hin=h[4][0], zurueck=h[5][0], waren=h[6]) for h in D['hr'].values()]
namen = {v: [dict(nr=k + str(i + 1), name=e[2], text=e[1], ort=ort(e[0])) for i, e in enumerate(N[k]) if e[0]] for k, v in ART.items()}
with open(ZIEL, 'w', encoding='utf-8') as f:
    f.write('# Erzeugt von tools/atlas_globus.py aus dem Artefakt „Globus von Pentagonien“ – nicht von Hand ändern.\n')
    yaml.safe_dump({'rundreisen': {t[0]: t[1] for t in D['t']}, 'orte': orte, 'handel': handel, 'namen': namen}, f, allow_unicode=True, sort_keys=False, width=1000)
print(len(orte), 'Orte,', sum(len(o['wege']) for o in orte.values()) // 2, 'Wege,', len(handel), 'Handelsrouten')
