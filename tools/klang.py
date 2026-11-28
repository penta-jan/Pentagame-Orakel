"""Baut die Klang-App: klang/index.html aus klang/vorlage.html + Texten aus main.tex,
Seitenzahlen aus main.pdf; kopiert main.pdf nach klang/pentagame-orakel.pdf.

Vorher das Buch bauen (xelatex main.tex, zweimal). Benötigt: pip install pypdf
Nach jeder neuen Fassung in klang/sw.js die VERSION hochzählen, damit installierte Apps aktualisieren.
"""
import json, os, re, shutil
import pypdf
from praeambel import WURZEL, zeilen

L = zeilen()


def clean(s):
    s = s.replace('~', ' ').replace('---', '—').replace('--', '–').replace('\\,', ' ')
    assert '\\' not in s and '{' not in s, s
    return s.strip()


def args(line, n):
    out = []; i = line.index('{')
    while len(out) < n:
        d = 0; j = i
        while True:
            if line[j] == '{': d += 1
            elif line[j] == '}':
                d -= 1
                if d == 0: break
            j += 1
        out.append(line[i + 1:j]); i = j + 1
        if len(out) < n: i = line.index('{', i)
    return out


pdf = os.path.join(WURZEL, 'main.pdf')
r = pypdf.PdfReader(pdf)
pg = {k: r.get_destination_page_number(v) + 1 for k, v in r.named_destinations.items()}
tr = []; pa = {}; bild = sinn = None
for i, l in enumerate(L):
    if l.startswith('\\tripelbild{'): bild = clean(args(l, 1)[0])
    if l.startswith('\\tripelvorgang{') or l.startswith('\\paarvorgang{'): sinn = clean(args(l, 1)[0])
    if l.startswith('\\spruch{'):
        n, a, b, c, w, t, u = args(l, 7); wr, wn = w.split(' ', 1)
        tr.append(dict(n=int(n), el=[a, b, c], wr=wr, wn=wn, titel=clean(t), urteil=clean(u), bild=bild, sinn=sinn,
                       licht=clean(args(L[i + 1], 1)[0]), schatten=clean(args(L[i + 2], 1)[0]), seite=pg['spruch:' + n]))
        bild = sinn = None
    if l.startswith('\\paar{'):
        a, b, t, u = args(l, 4)
        pa[a + '-' + b] = dict(titel=clean(t), urteil=clean(u), sinn=sinn, licht=clean(args(L[i + 1], 1)[0]),
                               schatten=clean(args(L[i + 2], 1)[0]), seite=pg['paar:' + a + '-' + b])
        sinn = None
el = {e: pg['element:' + e] for e in ['Holz', 'Feuer', 'Erde', 'Metall', 'Wasser']}
assert len(tr) == 60 and len(pa) == 20
daten = json.dumps(dict(tripel=tr, paare=pa, elemente=el), ensure_ascii=False)

k = os.path.join(WURZEL, 'klang')
vorlage = open(os.path.join(k, 'vorlage.html'), encoding='utf-8').read()
assert '__DATA__' in vorlage
open(os.path.join(k, 'index.html'), 'w', encoding='utf-8').write(vorlage.replace('__DATA__', daten))
shutil.copy(pdf, os.path.join(k, 'pentagame-orakel.pdf'))
print('klang/index.html und klang/pentagame-orakel.pdf geschrieben')
