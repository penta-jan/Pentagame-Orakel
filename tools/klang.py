"""Baut die Klang-App: klang/index.html aus klang/vorlage.html + Texten aus daten/de/*.yaml,
Seitenzahlen aus main.pdf; kopiert main.pdf nach klang/pentagame-orakel.pdf.

Vorher das Buch bauen (xelatex main.tex, zweimal). Benötigt: pip install pypdf
Nach jeder neuen Fassung in klang/sw.js die VERSION hochzählen, damit installierte Apps aktualisieren.
"""
import json, os, re, shutil
import pypdf
from praeambel import WURZEL, daten

SPRACHE = 'de'


def clean(s):
    """LaTeX-Auszeichnung der kurzen Texte in Klartext für die App."""
    s = s.replace('~', ' ').replace('---', '—').replace('--', '–').replace('\\,', ' ')
    assert '\\' not in s and '{' not in s, s
    return s.strip()


pdf = os.path.join(WURZEL, 'main.pdf')
r = pypdf.PdfReader(pdf)
pg = {k: r.get_destination_page_number(v) + 1 for k, v in r.named_destinations.items()}
T = daten('tripel', SPRACHE); P = daten('paare', SPRACHE); W = daten('wendungen', SPRACHE)
tr = []
for n in sorted(T, key=int):
    t = T[n]
    tr.append(dict(n=int(n), el=list(t['elemente']), wr=t['wendung'], wn=W[t['wendung']]['name'],
                   titel=clean(t['titel']), urteil=clean(t['urteil']), bild=clean(t['bild']), sinn=clean(t['sinn']),
                   licht=clean(t['licht']), schatten=clean(t['schatten']), seite=pg['spruch:%d' % int(n)]))
pa = {k: dict(titel=clean(p['titel']), urteil=clean(p['urteil']), sinn=clean(p['sinn']), licht=clean(p['licht']),
              schatten=clean(p['schatten']), seite=pg['paar:' + k]) for k, p in P.items()}
el = {e: pg['element:' + e] for e in ['Holz', 'Feuer', 'Erde', 'Metall', 'Wasser']}
assert len(tr) == 60 and len(pa) == 20
daten = json.dumps(dict(tripel=tr, paare=pa, elemente=el), ensure_ascii=False)

k = os.path.join(WURZEL, 'klang')
vorlage = open(os.path.join(k, 'vorlage.html'), encoding='utf-8').read()
assert '__DATA__' in vorlage
open(os.path.join(k, 'index.html'), 'w', encoding='utf-8').write(vorlage.replace('__DATA__', daten))
shutil.copy(pdf, os.path.join(k, 'pentagame-orakel.pdf'))
print('klang/index.html und klang/pentagame-orakel.pdf geschrieben')
