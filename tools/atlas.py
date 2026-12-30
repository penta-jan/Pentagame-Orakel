"""Atlas (main-atlas.tex): erzeugt build/atlas/de/*.tex aus daten/atlas/de.

    python3 tools/atlas.py            alles neu
    python3 tools/atlas.py stand      nur zeigen, wo Reiseführertext oder Geschichte noch fehlen

Eingaben: raeume.yaml (Aufbau, Reihenfolge, Länder), globus.yaml (Steckbriefe, Wege, Namen; vom Globus übernommen),
reisefuehrer.yaml mit wege.yaml (Texte mit Platzhaltern, gerechnet von tools/reise.py), geschichten/<Nr>.md
und die Sinn-Sätze aus daten/de/tripel.yaml als Mottos.
"""
import os, re, sys, yaml
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
argv, sys.argv = sys.argv, sys.argv[:1]
import reise
from atlas_register import Register

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATEN, ZIEL = os.path.join(WURZEL, 'daten', 'atlas', 'de'), os.path.join(WURZEL, 'build', 'atlas', 'de')
lade = lambda *p: yaml.safe_load(open(os.path.join(WURZEL, 'daten', *p), encoding='utf-8'))
G, R, T = lade('atlas', 'de', 'globus.yaml'), lade('atlas', 'de', 'raeume.yaml'), lade('de', 'tripel.yaml')
ORTE = G['orte']
SAGEN = lade('atlas', 'de', 'sagen.yaml') or {}
REG = Register(G, R, lade('atlas', 'de', 'register.yaml'))
STELLE = {n: r['titel'] for r in R['raeume'].values() for t in r['teile'] for n in t['orte']}
KOPF = '% Erzeugt von tools/atlas.py aus daten/atlas/de – nicht von Hand ändern.\n'
LAND = {n: l for l, v in R['laender'].items() for n in v['orte']}

def tex(s):
    s = re.sub(r'([%&#_$])', r'\\\1', str(s))
    s = re.sub(r'\*([^*\n]+)\*', r'\\emph{\1}', s)
    s = s.replace('...', '…').replace('m³/s', r'm\textsuperscript{3}/s')
    s = re.sub(r'(?<=\d) (?=(Uhr|Meilen|Fuß|Leute|mm|m\\text))', '~', s)
    return re.sub(r'(?<=\d)°', r'°', s)

# Vergleiche mit der Erde stehen nur auf dem Globus (Arbeitshilfe), nicht im Buch
ERDE = r'(?:Donau|Rheins?|Elbe|Weser|Isar|Neckar|Main|Spree|Po|Jangtse|Wolga|Mississippi|Niagara)\b'
def ohne_erde(s):
    s = re.sub(r' \((wie|größer|mehr)[^()]*' + ERDE + r'\)', '', s)
    s = re.sub(r'\((\d[^(),]*), [^()]*?' + ERDE + r'[^()]*\)', r'(\1)', s)
    s = re.sub(r',? wie (?:die|der|am) ' + ERDE, '', s)
    s = re.sub(r', [^,.:;()]*?' + ERDE + r'(?=[,.:;)])', '', s)
    return re.sub(r'm³/s, fast(?=[,:])', 'm³/s', s).replace(', so viel.', '.').replace('m³/s, und', 'm³/s und')

def absaetze(s): return '\n\n'.join(tex(a.strip()) for a in s.strip().split('\n\n'))

def geschichte(n):
    p = os.path.join(DATEN, 'geschichten', '%02d.md' % n)
    if not os.path.exists(p): return None
    kopf, text = open(p, encoding='utf-8').read().split('\n', 1)
    if kopf != '# %d %s' % (n, ORTE[n]['name']): raise SystemExit('%s: Überschrift „%s“ passt nicht zu „%s“' % (p, kopf, ORTE[n]['name']))
    return text

ZEILEN = [('Schauplatz', 'schauplatz'), ('Siedlung', 'siedlung'), ('Liefert', 'liefert'), ('Braucht', 'braucht'), ('Lage', 'lage'), ('Umgebung', 'umgebung'), ('Wasser', 'wasser'),
          (None, 'jahreslauf'), (None, 'gezeiten'), ('Boden', 'land'), ('Zone', 'zone'), ('Klima', 'wetter'), ('Der Planet', 'planet'),
          ('Pflanzen', 'pflanzen'), ('Tiere', 'tiere'), ('Im Orakel', 'bild')]

def initiale(text, n):
    """Erstes Wort als Initiale wie in der Fantasy-Ausgabe, in der Farbe des ersten Elements der Kulisse"""
    m = re.match(r'(\w)(\w*)', text)
    return '\\initiale{%s}{%s}{%s}%s' % (T[n]['elemente'][0], m.group(1), m.group(2), text[m.end():])

def zeit(w):
    """Reisedauer im Wortlaut des Globus, mit den Jahreszeiten"""
    j = w.get('jahreszeiten')
    if not j: return w['dauer']
    if j[0] == j[1]: return 'nur in den Wochen zwischen Nordwinter und Nordsommer offen, dann ' + j[2] if 'Eis geschlossen' in j[0] else w['dauer']
    return ', '.join('im %s %s' % (z, v) if 'Eis' in v else '%s im %s' % (v, z) for v, z in zip(j, ('Nordwinter', 'Nordsommer')))

def weiter(n):
    """Empfehlungen für die Weiterreise wie auf dem Globus: zuerst die nächste Station der beiden Rundreisen"""
    naechste = {}
    for name, l in G['rundreisen'].items(): naechste.setdefault(l[(l.index(n) + 1) % len(l)], []).append(name)
    z = ['\\begin{weiterreise}']
    for w in sorted(ORTE[n]['wege'], key=lambda w: (-len(naechste.get(w['ziel'], [])), 'Große Reise' not in naechste.get(w['ziel'], []), w['meilen'])):
        z.append('\\weiter{%s}{%d}{%s}{%s}' % (tex('%s, %s Meilen, %s' % (w['text'], punkt(w['meilen']), zeit(w))), w['ziel'], tex(ORTE[w['ziel']]['name']), ' und '.join(naechste.get(w['ziel'], []))))
    return '\n'.join(z + ['\\end{weiterreise}'])

def kulisse(n):
    o = dict(ORTE[n], wasser=ohne_erde(ORTE[n]['wasser']))
    o['liefert'], o['braucht'] = re.match(r'Liefert (.*?)\. Braucht (.*)\.$', o['handel']).groups()
    z = ['\\kulisse{%d}{%s}{%s}' % (n, tex(o['name']), tex(o['art'] if LAND[n] == 'Inseln' else LAND[n] + ', ' + o['art'])), '\\begin{steckbrief}']
    for titel, k in ZEILEN:
        if k not in o: continue
        v = o[k]
        if titel is None: titel, v = v
        if k == 'bild': v = '%s (%s)' % (v, o['klima'])
        z.append('\\zeile{%s}{%s}' % (tex(titel), tex(v[0].upper() + v[1:])))
    z.append('\\end{steckbrief}')
    # Reihenfolge (Jan, 29.12.): Beschreibung, Sage, Verkehrsanbindung, Wegetafel
    ab = reise.absaetze(n) if n in reise.O else []
    v = next((i for i, a in enumerate(ab) if a.startswith('Verkehrsanbindung: ')), len(ab))
    satz = lambda l: REG.text(re.sub(r'(^|\n\n)(Sehenswert|Baukunst|Kultur und Sport|Verkehrsanbindung): ', r'\1\\stichwort{\2}', absaetze('\n\n'.join(l))), n)
    if ab[:v]: z += ['\\reisefuehrer', satz(ab[:v])]
    if n in SAGEN:  # Ursprungssage, abgesetzt zwischen Beschreibung und Verkehrsanbindung (Gestalt: \sagenart in main-atlas.tex)
        t = SAGEN[n]['thema']
        z.append('\\begin{sage}{%s}\n%s\n\\end{sage}' % (tex(t[0].upper() + t[1:]), REG.text(initiale(absaetze(SAGEN[n]['text']), n), n)))
    if ab[v:]: z.append(satz(ab[v:]))
    z.append('\\begin{wegetafel}')
    for w in sorted(o['wege'], key=lambda w: w['meilen']):
        z.append('\\weg{%d}{%s}{%s}{%s}{%s}' % (w['ziel'], tex(ORTE[w['ziel']]['name']), '{:,}'.format(w['meilen']).replace(',', '.'), tex(w['dauer']), tex(', '.join(w['mittel']))))
    z.append('\\end{wegetafel}')
    z.insert(1, '\\nochoffen{%d}{%d}' % (n not in reise.O, not geschichte(n)))
    return '\n'.join(z) + '\n'

def erzaehlung(n):
    return '\\geschehen{%d}{%s}{%s}\n%s\n\\schlussstern\n%s\n' % (n, tex(ORTE[n]['name']), tex(T[n]['sinn']), REG.text(initiale(absaetze(geschichte(n)), n), n), weiter(n))

def tafel(name, spalten, kopf, zeilen):
    schreibe('tafel-' + name, '\\tafelanfang\n\\begin{xltabular}{\\linewidth}{%s}\n\\toprule %s \\\\\\midrule\\endhead\\bottomrule\\endfoot\n%s\n\\end{xltabular}\n\\tafelende\n' % (spalten, ' & '.join('\\textbf{%s}' % k for k in kopf), '\n'.join(' & '.join(z) + ' \\\\' for z in zeilen)))

def schreibe(name, text):
    os.makedirs(os.path.dirname(os.path.join(ZIEL, name)), exist_ok=True)
    with open(os.path.join(ZIEL, name + '.tex'), 'w', encoding='utf-8') as f: f.write(KOPF + text)

punkt = lambda x: '{:,}'.format(x).replace(',', '.')
nr = lambda l: ', '.join('\\ort{%d}' % n for n in sorted(l))

def tafeln():
    name = lambda x: REG.absatz(tex(x), 'kap')
    zahl = lambda n: int(re.search(r'([\d.]+) Leute', ORTE[n]['siedlung']).group(1).replace('.', ''))
    tafel('laender', '@{}lrL@{}', ['Land', 'Mio. Leute', 'Kulissen'], [[l, str(v['mio']).replace('.', ','), nr(v['orte'])] for l, v in R['laender'].items()])
    tafel('staedte', '@{}rLlrr@{}', ['Nr.', 'Ort', 'Land', 'Leute', 'Seite'], [['\\ort{%d}' % n, '\\zurkulisse{%d}{%s}' % (n, tex(ORTE[n]['name'])), LAND[n], punkt(zahl(n)), '\\seitevon{%d}' % n] for n in sorted(ORTE, key=lambda n: (-zahl(n), n))[:20]])
    N = G['namen']; fuss = lambda x: int(re.search(r'rund ([\d.]+) Fuß', x['text']).group(1).replace('.', '')) if 'Fuß' in x['text'] else 0
    ohne = lambda x: re.sub(r';? ?rund [\d.]+ Fuß', '', x['text'])
    tafel('gipfel', '@{}lrL@{}', ['Gipfel', 'Fuß', 'Lage'], [[name(x['name']), punkt(fuss(x)), tex(ohne(x))] for x in sorted(N['gipfel'], key=lambda x: -fuss(x))])
    tafel('vulkane', '@{}lrL@{}', ['Vulkan', 'Fuß', 'Zustand und Lage'], [[name(x['name']), punkt(fuss(x)) if fuss(x) else '–', tex(ohne(x))] for x in sorted(N['vulkane'], key=lambda x: -fuss(x)) if x['name']])
    def quadrat(x):
        m = re.search(r'([\d.,]+)( Mio\.)? Quadratmeilen', x['text']); return int(float(m.group(1).replace(',', '.')) * 1e6) if m.group(2) else int(m.group(1).replace('.', ''))
    def flaechen(l):
        s = {}
        for x in l:
            if x['name'] and 'Quadratmeilen' in x['text']:
                a, m = s.get(x['name'], (0, 0)); s[x['name']] = (a + quadrat(x), m + 1)
        return sorted(s.items(), key=lambda t: -t[1][0])
    tafel('meere', '@{}Lr@{}', ['Meer', 'Quadratmeilen'], [[name(a), punkt(b[0])] for a, b in flaechen(N['meere'])])
    tafel('inseln', '@{}Lrr@{}', ['Insel oder Gruppe', 'Inseln', 'Quadratmeilen'], [[name(a), str(b[1]), punkt(b[0])] for a, b in flaechen(N['inseln'])])
    faelle = [re.match(r'([^,:]+)', x['text']).group(1) + '|' + x['text'] for x in N['faelle']]
    tafel('handel', '@{}rrrL@{}', ['Strecke', 'Meilen', 'Dauer', 'Waren'], [['\\ort{%d}–\\ort{%d}' % (h['von'], h['nach']), punkt(h['meilen']), tex(h['hin']), tex(h['waren'])] for h in G['handel']])

if __name__ == '__main__':
    alle = [n for r in R['raeume'].values() for t in r['teile'] for n in t['orte']]
    if sorted(alle) != list(range(1, 61)): raise SystemExit('raeume.yaml: jede Kulisse muss genau einmal vorkommen (doppelt oder fehlend: %s)' % sorted(set(n for n in range(1, 61) if alle.count(n) != 1)))
    # Jahrfünfte und die Stockwerke von Ziegelhausen sind im Fünfersystem notiert: keine Ziffern 5 bis 9
    texte = ' '.join(str(v) for o in reise.O.values() for v in o.values()) + open(os.path.join(WURZEL, 'kapitel', 'atlas', 'de', 'mond.tex'), encoding='utf-8').read() + geschichte(59)
    falsch = [a for l in re.findall(r'(\d+)\. (?:bis zum (\d+)\. )?(?:Jahrfünft|Stock)|Stock (\d+)', texte) for a in l if re.search('[5-9]', a)]
    if falsch: raise SystemExit('Jahrfünft oder Stockwerk mit Ziffer 5 bis 9 (Fünfersystem): %s' % ', '.join(falsch))
    offen = [n for n in sorted(alle) if not (n in reise.O and geschichte(n))]
    print('fertig: %d von 60, offen: %s' % (60 - len(offen), ' '.join(map(str, offen))))
    if argv[1:] != ['stand']:
        # Einleitungen aus kapitel/atlas/de/ mit Links und Registermarken
        def kapitel(name): schreibe('kapitel/' + name, REG.text(open(os.path.join(WURZEL, 'kapitel', 'atlas', 'de', name + '.tex'), encoding='utf-8').read(), 'kap'))
        tafeln(); kapitel('mond')
        # je Kulisse zwei Dateien, damit Atlas und Geschichten sich trennen lassen (Schalter in main-atlas.tex)
        for k, r in R['raeume'].items():
            kapitel(k)
            for n in [n for t in r['teile'] for n in t['orte']]:
                schreibe('ort/%02d' % n, kulisse(n))
                if geschichte(n): schreibe('geschichte/%02d' % n, erzaehlung(n))
            z = ''
            for t in r['teile']:
                z += '\\teilraum{%s}{%s}\n' % (tex(t['name']), t.get('karte', ''))
                if t.get('verweise'):
                    z += '\\begin{anderswo}\n' + ''.join('\\verweisort{%d}{%s}{%s}{%s}\n' % (n, tex(ORTE[n]['name']), LAND[n], tex(STELLE[n])) for n in t['verweise']) + '\\end{anderswo}\n'
                for n in t['orte']: z += '\\atlasort{%02d}\n' % n + ('\\atlasgeschichte{%02d}\n' % n if geschichte(n) else '')
            schreibe('kulissen-' + k, z)
        schreibe('register', REG.zeilen())
        if REG.ohne_treffer(): print('register.yaml, ohne Treffer: ' + '; '.join(REG.ohne_treffer()))
