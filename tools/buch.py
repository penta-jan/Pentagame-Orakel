"""Erzeugt die Einträge des Buchs aus den YAML-Daten.

    python3 tools/buch.py de        # schreibt build/de/*.tex

Eingaben: daten/<sprache>/{oberflaeche,elemente,richtungen,paare,wendungen,tripel}.yaml
Ausgaben: build/<sprache>/{oberflaeche,elemente,richtungen,paare,wendungen,tripel}.tex,
eingebunden aus kapitel/<sprache>/*.tex.

Was sich aus der Struktur ergibt (welche Tripel zu einem Paar gehören, Nummern, Reihenfolge),
wird hier berechnet und steht nicht in den Daten.
"""
import os, re, sys
import yaml

WURZEL = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
EL = ['Holz', 'Feuer', 'Erde', 'Metall', 'Wasser']          # Reihenfolge im Wandlungskreis
SCHRITTE = [1, 4, 2, 3]                                       # Buchreihenfolge +1, −1, +2, −2 als Schritte im Kreis
ZEICHEN = {1: '+1', 4: '−1', 2: '+2', 3: '−2'}
ROEMISCH = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII']
# Die zwei Schritte jeder Wendung im Wandlungskreis (1 = +1, 2 = +2, 3 = −2, 4 = −1)
WENDUNG = {'I': (1, 1), 'II': (1, 2), 'III': (1, 3), 'IV': (4, 4), 'V': (4, 2), 'VI': (4, 3),
           'VII': (2, 1), 'VIII': (2, 4), 'IX': (2, 2), 'X': (3, 1), 'XI': (3, 4), 'XII': (3, 3)}
# Dreiecksform: stumpf (drei Nachbarn im Kreis) = Yin, spitz (eines ausgelassen) = Yang
def _stumpf(s1, s2):
    ecken = {0, s1 % 5, (s1 + s2) % 5}
    return any(ecken == {k % 5, (k + 1) % 5, (k + 2) % 5} for k in range(5))


DREIECK = {w: 'Yin' if _stumpf(*st) else 'Yang' for w, st in WENDUNG.items()}


def schritt(a, b):
    return (EL.index(b) - EL.index(a)) % 5


def ziel(a, s):
    return EL[(EL.index(a) + s) % 5]


def nachbar(tripel, i, richtung):
    """Nachbar eines Tripels: an Stelle i (0..2) im Wandlungskreis vor (+1) oder zurück (−1) bis zum nächsten freien Element."""
    t = list(tripel)
    while True:
        t[i] = ziel(t[i], richtung % 5)
        if t[i] not in tripel:
            return t


def nachbarn(tripel):
    """Die sechs Nachbarn in der Reihenfolge a−, a+, b−, b+, c−, c+ (links, rechts, unten, oben, hinten, vorne)."""
    return [nachbar(tripel, i, r) for i in range(3) for r in (-1, 1)]


def inverse_wendung(w):
    s1, s2 = WENDUNG[w]
    return next(v for v, st in WENDUNG.items() if st == ((-s2) % 5, (-s1) % 5))


def paarnummer(a, b):
    return 4 * EL.index(a) + SCHRITTE.index(schritt(a, b)) + 1


def lade(sprache, name):
    with open(os.path.join(WURZEL, 'daten', sprache, name + '.yaml'), encoding='utf-8') as f:
        return yaml.safe_load(f)


# ---------------------------------------------------------------- Oberfläche

def oberflaeche(ui, E, R, Wd):
    """Texte der Makros (\\uiImLicht …) und Namen von Elementen, Richtungen, Wendungen als TeX-Definitionen."""
    z = ['% Erzeugt von tools/buch.py aus daten/<sprache>/*.yaml – nicht von Hand ändern.']
    for k, v in ui['texte'].items():
        n = max([int(c) for c in re.findall(r'#(\d)', v)] or [0])
        z.append('\\newcommand{\\ui%s}%s{%s}' % (k, '[%d]' % n if n else '', v))
    for a in EL:
        z.append('\\expandafter\\def\\csname elname%s\\endcsname{%s}' % (a, E[a]['name']))
    for s in (1, 2, 3, 4):
        z.append('\\expandafter\\def\\csname bzname%d\\endcsname{%s}' % (s, R[s]['name']))
        z.append('\\expandafter\\def\\csname bzverb%d\\endcsname{%s}' % (s, R[s]['verb']))
        z.append('\\expandafter\\def\\csname bznr %s\\endcsname{%d}' % (R[s]['name'], s))
    for w in ROEMISCH:
        z.append('\\expandafter\\def\\csname mustername %s\\endcsname{%s}' % (w, Wd[w]['name']))
        z.append('\\expandafter\\def\\csname musterdreieck %s\\endcsname{%s}' % (w, ui['dreiecke'][DREIECK[w]]))
    return '\n'.join(z) + '\n'


# ---------------------------------------------------------------- Tripel

def tripel_liste(T):
    return sorted(T.items())


def tripel(T, Wd):
    out = []
    gruppe = None
    nummer = {tuple(t['elemente']): n for n, t in T.items()}
    for n, t in tripel_liste(T):
        a, b, c = t['elemente']
        if a != gruppe:
            if gruppe is not None:
                out.append('')
            out.append('\\newpage')
            out.append('\\markright{\\element{%s}}\\verzgr{%s}' % (a, a))
            gruppe = a
        else:
            out.append('\\newpage')
        out.append('\\tripelbild{%s}' % t['bild'])
        out.append('\\tripelvorgang{%s}' % t['sinn'])
        out.append('\\tripelgemuet{%s}' % t['gemuet'])
        d, e = [x for x in EL if x not in (a, b, c)]
        out.append('\\tripelergaenzung{%s}{%s}' % (d, e))
        inv = nummer[(c, b, a)]
        out.append('\\tripelnachbarn{%s}{\\hyperlink{spruch:%d}{\\textit{%d~%s}}}' % (
            ' '.join('\\nachbarlink{%d}' % nummer[tuple(x)] for x in nachbarn((a, b, c))), inv, inv, T[inv]['titel']))
        out.append('\\spruch{%d}{%s}{%s}{%s}{%s %s}{%s}{%s}' % (n, a, b, c, t['wendung'], Wd[t['wendung']]['name'], t['titel'], t['urteil']))
        out.append('  {%s}' % t['licht'])
        out.append('  {%s}' % t['schatten'])
        out.append('\\geschichtezu{tripel-%d}' % n)
    return '\n'.join(out) + '\n'


# ---------------------------------------------------------------- Paare

def mischung(n, t, gross='0.5em'):
    a, b, c = t['elemente']
    return '\\mbox{\\hyperlink{spruch:%d}{\\mycombination[%s]{%s}{%s}{%s}\\,%d}}' % (n, gross, a, b, c, n)


def paare(P, T, ui):
    out = []
    for a in EL:
        out.append('\\newpage')
        out.append('\\markright{\\element{%s}}\\verzgr{%s}' % (a, a))
        for k, s in enumerate(SCHRITTE):
            b = ziel(a, s)
            p = P['%s-%s' % (a, b)]
            if k:
                out.append('\\newpage')
            out.append('\\paarvorgang{%s}' % p['sinn'])
            out.append('\\paargemuet{%s}' % p['gemuet'])
            out.append('\\paar{%s}{%s}{%s}{%s}' % (a, b, p['titel'], p['urteil']))
            out.append('  {%s}' % p['licht'])
            out.append('  {%s}' % p['schatten'])
            vorn = [mischung(n, t, '0.42em') for n, t in sorted(T.items()) if t['elemente'][:2] == [a, b]]
            hinten = [mischung(n, t, '0.42em') for n, t in sorted(T.items()) if t['elemente'][1:] == [a, b]]
            out.append('  {{\\small %s}\\par\\smallskip' % ui['texte']['AlleSechsTripel'])
            out.append('   \\begin{tabular*}{\\linewidth}{@{}l@{\\extracolsep{\\fill}}l@{}l@{}l@{}l@{}l@{}}')
            out.append('   %s' % ' & '.join(vorn + hinten))
            out.append('   \\end{tabular*}\\par')
            rest = [x for x in EL if x not in (a, b)]
            ergaenzt = [mischung(n, t, '0.42em') for n, t in sorted(T.items()) if sorted(t['elemente']) == sorted(rest)]
            out.append('  \\smallskip{\\small %s}\\par\\smallskip' % ui['texte']['ErgaenztTripel'])
            out.append('   \\begin{tabular*}{\\linewidth}{@{}l@{\\extracolsep{\\fill}}l@{}l@{}l@{}l@{}l@{}}')
            out.append('   %s' % ' & '.join(ergaenzt))
            out.append('   \\end{tabular*}\\par')
            out.append('  \\smallskip{\\small %s~\\hyperlink{paar:%s-%s}{\\textit{\\paarzeichenvon{%d}~%s}}}\\par}' % (
                ui['texte']['DasInverse'], b, a, paarnummer(b, a), P['%s-%s' % (b, a)]['titel']))
            out.append('\\geschichtezu{paar-%s-%s}' % (a, b))
    return '\n'.join(out) + '\n'


# ---------------------------------------------------------------- Wendungen

def wendungen(Wd, T, R, ui):
    bloecke = []
    for w in ROEMISCH:
        d = Wd[w]
        s1, s2 = WENDUNG[w]
        rn = lambda s: R[s]['name']
        z = ['\\markright{%s \\quad %s}' % (w, d['name']),
             '\\begin{orakelblock}',
             '\\musterkopf{%s}{%s}{%d}{%d}{%s}{%s}{%s}' % (w, d['name'], s1, s2, rn(s1), rn(s2), rn((s1 + s2) % 5)),
             '\\textbf{%s}\\par' % d['urteil'],
             '\\gemuetzeile{%s}' % d['gemuet'],
             '\\smallskip',
             '\\lichtschatten{%s}' % d['licht'],
             '  {%s}' % d['schatten'],
             '\\linkteil',
             '{\\small %s}\\\\*[0.5ex] %s' % (ui['texte']['AlleFuenfTripel'],
                 ' \\hfill '.join(mischung(n, t) for n, t in sorted(T.items()) if t['wendung'] == w) + '\\par'),
             '\\smallskip{\\small %s~\\hyperlink{muster:%s}{\\textit{%s.~%s}}}\\par' % (ui['texte']['DasInverse'], inverse_wendung(w), inverse_wendung(w), Wd[inverse_wendung(w)]['name']),
             '\\end{orakelblock}',
             '\\newpage']
        bloecke.append('\n'.join(z) + '\n')
    return '\\newpage\n' + '\n'.join(bloecke)


# ---------------------------------------------------------------- Richtungen

def paarlink(a, b):
    return '\\mbox{\\hyperlink{paar:%s-%s}{\\mypair{%s}{%s}}}' % (a, b, a, b)


def richtungen(R, ui):
    bloecke = []
    for s in SCHRITTE:
        r = R[s]
        lbl = ZEICHEN[s]
        z = ['\\markright{%s \\quad %s}' % (lbl, r['name']),
             '\\begin{orakelblock}',
             '\\verz{%s}{%s}{beziehung:%d}\\hypertarget{beziehung:%d}{{\\Large\\bfseries %s}}\\par' % (lbl, r['name'], s, s, lbl),
             '\\smallskip',
             '\\diagbox{\\richtungskreis{%d}}\\par' % s,
             '\\smallskip',
             '{\\large\\bfseries %s}\\par' % r['name'],
             '{\\cjk %s}~%s\\par' % (r['zeichen'], r['pinyin']),
             '\\smallskip',
             '',
             '\\textit{%s}\\\\' % r['weg'][0],
             '\\textit{%s}\\par' % r['weg'][1],
             '\\medskip',
             '\\begin{minipage}{\\textwidth}\\small\\setlength{\\parindent}{0pt}\\setlength{\\parskip}{0.5ex}',
             r['text'].rstrip('\n'),
             '\\end{minipage}',
             '\\end{orakelblock}',
             '\\newpage',
             '\\begin{orakelblock}',
             # Leerzeile in Höhe der Nummer links, Brett so groß wie der Kreis links: Mittelpunkte gleich hoch
             '{\\Large\\bfseries\\strut}\\par',
             '\\vspace{\\dimexpr\\smallskipamount-1.7mm\\relax}',  # ausgemessen: sonst steht das Brett 1,7 mm tiefer
             '\\brettbox{\\beziehungsbrett{%d}}\\par' % s,
             '\\medskip',
             '\\textbf{%s}\\par' % r['urteil'],
             '\\gemuetzeile{%s}' % r['gemuet'],
             '\\smallskip',
             '\\lichtschatten{%s}' % r['licht'],
             '  {%s}' % r['schatten'],
             '\\linkteil',
             '{\\small %s}\\\\*[0.5ex] %s' % (ui['texte']['AlleFuenfPaare'], ' \\hfill '.join(paarlink(a, ziel(a, s)) for a in EL) + '\\par'),
             '\\smallskip{\\small %s~\\hyperlink{beziehung:%d}{\\textit{%s~%s}}}\\par' % (ui['texte']['DasInverse'], 5 - s, ZEICHEN[5 - s], R[5 - s]['name']),
             '\\end{orakelblock}',
             '\\newpage']
        bloecke.append('\n'.join(z) + '\n')
    return '\n'.join(bloecke) + '\n'


# ---------------------------------------------------------------- Elemente

def elemente(E, ui):
    bloecke = []
    for a in EL:
        e = E[a]
        z = ['\\markright{\\element{%s}}' % a,
             '\\begin{orakelblock}',
             '\\verz{}{%s}{element:%s}\\hypertarget{element:%s}{\\tikz{\\elementkreis{1.6em}{0}{%s}}}\\par' % (e['name'], a, a, a),
             '\\smallskip',
             '{\\large\\bfseries %s}\\par' % e['name'],
             '{\\cjk %s}~%s\\par' % (e['zeichen'], e['pinyin']),
             '\\smallskip',
             '\\textit{%s}\\par' % e['spruch'],
             '\\smallskip',
             '{\\small\\renewcommand{\\arraystretch}{1.1}%',
             '\\begin{tabular}{@{}r@{\\quad}l@{}}',
             ' \\\\\n'.join('%s & %s' % (k, v) for k, v in e['tabelle'].items()),
             '\\end{tabular}\\par}',
             '\\medskip',
             '\\begin{minipage}{\\textwidth}\\small\\setlength{\\parindent}{0pt}\\setlength{\\parskip}{0.5ex}',
             e['text'].rstrip('\n'),
             '\\end{minipage}',
             '\\end{orakelblock}',
             '\\newpage',
             '\\begin{orakelblock}',
             '\\elementbezug{%s}\\par' % a,
             '\\medskip',
             '\\textbf{%s}\\par' % e['urteil'],
             '\\smallskip',
             '\\lichtschatten{%s}' % e['licht'],
             '  {%s}' % e['schatten'],
             '\\linkteil',
             '{\\small %s}\\\\*[0.5ex] %s' % (ui['texte']['DieVierPaare'], ' \\hfill '.join(paarlink(a, ziel(a, s)) for s in SCHRITTE) + '\\par'),
             '\\end{orakelblock}',
             '\\newpage']
        bloecke.append('\n'.join(z) + '\n')
    return ''.join(bloecke)


def schreibe(sprache):
    ui = lade(sprache, 'oberflaeche')
    T = {int(k): v for k, v in lade(sprache, 'tripel').items()}
    P = lade(sprache, 'paare')
    Wd = lade(sprache, 'wendungen')
    R = {int(k): v for k, v in lade(sprache, 'richtungen').items()}
    E = lade(sprache, 'elemente')
    ziel_dir = os.path.join(WURZEL, 'build', sprache)
    os.makedirs(ziel_dir, exist_ok=True)
    teile = {'oberflaeche': oberflaeche(ui, E, R, Wd), 'tripel': tripel(T, Wd), 'paare': paare(P, T, ui),
             'wendungen': wendungen(Wd, T, R, ui), 'richtungen': richtungen(R, ui), 'elemente': elemente(E, ui)}
    for name, text in teile.items():
        with open(os.path.join(ziel_dir, name + '.tex'), 'w', encoding='utf-8') as f:
            f.write(text)
    return teile


if __name__ == '__main__':
    schreibe(sys.argv[1] if len(sys.argv) > 1 else 'de')
