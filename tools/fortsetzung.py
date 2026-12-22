#!/usr/bin/env python3
"""Fortsetzungen der Fantasy-Geschichten: „Weiter: Lies X oder Y.“

Regel des Inhalts: Wer zuletzt gehandelt hat (c), beginnt die nächste Geschichte mit den beiden,
die zugesehen haben (d, e). Die beiden Empfehlungen sind also immer c-d-e und c-e-d. Offen ist nur,
welche zuerst genannt wird. Diese Reihenfolge steht in daten/fantasy/fortsetzung.yaml und ist so
gewählt, dass, wer immer der ersten folgt, alle 60 Geschichten liest, und ebenso, wer immer der zweiten folgt.

    python3 tools/fortsetzung.py pruefe        # Tabelle prüfen: Runden der ersten und zweiten Empfehlung
    python3 tools/fortsetzung.py suche [n]     # neue Tabelle mit möglichst wenigen Ausnahmen (Zufallsstart n)
    python3 tools/fortsetzung.py statistik     # Zahlen für den Anhang (Regeln, Ausnahmen, Lösungen)
    python3 tools/fortsetzung.py bilder        # Zifferblätter für den Anhang: build/fantasy/zifferblatt-*.tex
    python3 tools/fortsetzung.py zaehle        # alle 2^30 Tabellen durchzählen (C, gcc; etwa zwei Minuten)
    python3 tools/fortsetzung.py weg2 [sek]    # Weg II neu berechnen (c-b-x / c-x-b, nach Jahreszeiten; ortools)

Begriffe: Eine „Weiche“ sind die beiden Geschichten a-b-c und b-a-c (dieselben Handelnden, dasselbe Ende c).
Beide führen zu denselben zwei Fortsetzungen c-d-e und c-e-d. Damit jede Geschichte genau einmal als erste
Empfehlung vorkommt, müssen die beiden Geschichten einer Weiche verschieden weisen: Die Tabelle ist eine
Wahl je Weiche (30 Weichen, also 2^30 Tabellen). Eine Wahl heißt „gerade“, wenn a-b-c zu der Fortsetzung
weist, deren erster Zuschauer im Uhrzeigersinn nach c vor dem zweiten kommt, wobei a im Uhrzeigersinn nach c
vor b kommt; sonst „gekreuzt“.
"""
import itertools
import os
import random
import sys
from fractions import Fraction

import yaml

EL = ['Holz', 'Feuer', 'Erde', 'Metall', 'Wasser']
WURZEL = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
TABELLE = os.path.join(WURZEL, 'daten', 'fantasy', 'fortsetzung.yaml')


def lade(p):
    with open(p, encoding='utf-8') as f:
        return yaml.safe_load(f)


def nummern():
    T = lade(os.path.join(WURZEL, 'daten', 'de', 'tripel.yaml'))
    return {tuple(EL.index(x) for x in v['elemente']): n for n, v in T.items()}


NR = nummern()
TRIPEL = {n: t for t, n in NR.items()}


def rest(t):
    return [x for x in range(5) if x not in t]


def nach(x, c):
    """Abstand im Uhrzeigersinn von c bis x (1..4)."""
    return (x - c) % 5


def fortsetzungen(n):
    """Die beiden Fortsetzungen von Geschichte n, Zuschauer im Uhrzeigersinn nach c geordnet."""
    a, b, c = TRIPEL[n]
    d, e = sorted(rest((a, b, c)), key=lambda x: nach(x, c))
    return NR[(c, d, e)], NR[(c, e, d)]


def weichen():
    """30 Weichen: (n_vorn, n_hinten, Lage), n_vorn = a-b-c mit a im Uhrzeigersinn nach c vor b.
    Lage = Abstände von a und b hinter c, z. B. (1, 3): eine Orbit-Klasse der Drehung."""
    out = []
    for c in range(5):
        for a, b in itertools.combinations(sorted(rest((c,)), key=lambda x: nach(x, c)), 2):
            out.append((NR[(a, b, c)], NR[(b, a, c)], (nach(a, c), nach(b, c))))
    return out


WEICHEN = weichen()
LAGEN = sorted({w[2] for w in WEICHEN})          # sechs Lagen, je fünf Weichen (eine je Figur c)


def tabelle_aus_bits(bits):
    """bits[i] = 0 gerade, 1 gekreuzt  →  {n: erste Empfehlung}"""
    erste = {}
    for (vorn, hinten, _), bit in zip(WEICHEN, bits):
        g, k = fortsetzungen(vorn)          # gerade: vorn → g, hinten → k
        erste[vorn], erste[hinten] = (g, k) if not bit else (k, g)
    return erste


def bits_aus_tabelle(erste):
    return [0 if erste[v] == fortsetzungen(v)[0] else 1 for v, h, _ in WEICHEN]


def zweite(erste):
    return {n: [m for m in fortsetzungen(n) if m != erste[n]][0] for n in erste}


def runden(f):
    gesehen, out = set(), []
    for s in sorted(f):
        if s in gesehen:
            continue
        x, weg = s, []
        while x not in gesehen and x not in weg:
            weg.append(x); x = f[x]
        if x in weg:
            out.append(weg[weg.index(x):])
        gesehen.update(weg)
    return sorted(out, key=len, reverse=True)


def runde(f, start=1):
    out, x = [start], f[start]
    while x != start:
        out.append(x); x = f[x]
    return out


def ok(erste):
    return len(runden(erste)) == 1 and len(runden(zweite(erste))) == 1


# ---------------------------------------------------------------- Weg II

# Zweiter Weg durch die Geschichten: Wer zuletzt an der Reihe war (c), beginnt; wer zuvor gehandelt hat (b),
# bleibt; einer der beiden Zuschauer kommt dazu: c-b-x oder c-x-b (x = d oder e), vier Möglichkeiten.
# Eine feste Regel trägt nicht (keines der sechs Muster bildet eine Runde); die Tabelle in fortsetzung.yaml
# (weg2: erste, zweite) ist so gewählt, dass beide Empfehlungen je eine Runde durch alle 60 bilden und
# möglichst dem Lauf des Jahres folgen (weg2: jahreszeiten, Anfang und Ende jeder Geschichte).
# Warum nicht einfach b-c-x („zwei bleiben, der Erste geht“)? Jede solche Tabelle ist eine gerade Permutation
# der 60 Geschichten, eine Runde durch alle 60 aber eine ungerade.

ZEITEN = ['Frühjahr', 'Sommer', 'Herbst', 'Winter']
KOSTEN = [0, 0, 2, 4]          # gleiche oder nächste Jahreszeit: 0; eine übersprungen: 2; zurück: 4; unbekannt: 1


def fortsetzungen2(n):
    a, b, c = TRIPEL[n]
    return [NR[(c, b, x)] for x in rest((a, b, c))] + [NR[(c, x, b)] for x in rest((a, b, c))]


def lade_weg2():
    if not os.path.exists(TABELLE):
        return None
    w = lade(TABELLE).get('weg2')
    if not w or 'erste' not in w:
        return None
    f1 = {int(k): v for k, v in w['erste'].items()}
    f2 = {int(k): v for k, v in w['zweite'].items()}
    for n in f1:
        if f1[n] not in fortsetzungen2(n) or f2[n] not in fortsetzungen2(n) or f1[n] == f2[n]:
            raise SystemExit('fortsetzung.yaml, weg2: %d → %d/%d passt nicht' % (n, f1[n], f2[n]))
    return f1, f2


def jahreszeiten():
    w = (lade(TABELLE).get('weg2') or {}).get('jahreszeiten', {})
    return {int(k): tuple(ZEITEN.index(x) if x else None for x in v) for k, v in w.items()}


def jahreskosten(f, zeiten):
    def k(m, n):
        e, s = zeiten.get(m, (None, None))[1], zeiten.get(n, (None, None))[0]
        return 1 if e is None or s is None else KOSTEN[(s - e) % 4]
    return sum(k(n, f[n]) for n in f)


def suche_weg2(sekunden=240):
    """Beide Empfehlungen je eine Runde, möglichst wenig gegen den Lauf des Jahres (braucht ortools)."""
    from ortools.sat.python import cp_model
    zeiten = jahreszeiten()
    m = cp_model.CpModel()
    kanten = {(n, t): i for n in TRIPEL for i, t in enumerate(fortsetzungen2(n))}
    A = {k: m.NewBoolVar('') for k in kanten}
    B = {k: m.NewBoolVar('') for k in kanten}
    m.AddCircuit([(n - 1, t - 1, A[n, t]) for n, t in kanten])
    m.AddCircuit([(n - 1, t - 1, B[n, t]) for n, t in kanten])
    for k in kanten:
        m.Add(A[k] + B[k] <= 1)
    kosten = {k: jahreskosten({k[0]: k[1]}, zeiten) for k in kanten}
    # nebenbei: erste möglichst c-b-x, zweite möglichst c-x-b
    m.Minimize(sum(10 * kosten[k] * (A[k] + B[k]) + (kanten[k] >= 2) * A[k] + (kanten[k] < 2) * B[k] for k in kanten))
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = sekunden
    s.parameters.num_workers = 8
    s.Solve(m)
    f1 = {n: t for (n, t) in kanten if s.Value(A[n, t])}
    f2 = {n: t for (n, t) in kanten if s.Value(B[n, t])}
    return f1, f2


def schreibe_weg2(f1, f2):
    alt = open(TABELLE, encoding='utf-8').read()
    w = lade(TABELLE).get('weg2', {})
    vorn = alt[:alt.index('\nweg2:') + 1] if '\nweg2:' in alt else alt
    z = ['weg2:',
         '  # Weg II: c-b-x oder c-x-b (wer zuletzt an der Reihe war, beginnt; wer zuvor gehandelt hat, bleibt;',
         '  # einer der beiden Zuschauer kommt dazu). Erzeugt mit tools/fortsetzung.py weg2.',
         '  jahreszeiten:   # Anfang und Ende jeder Geschichte (~: unbestimmt)']
    for n in sorted(TRIPEL):
        a, e = w.get('jahreszeiten', {}).get(n, [None, None])
        z.append('    %d: [%s, %s]' % (n, a or '~', e or '~'))
    z.append('  erste:')
    z += ['    %d: %d' % (n, f1[n]) for n in sorted(f1)]
    z.append('  zweite:')
    z += ['    %d: %d' % (n, f2[n]) for n in sorted(f2)]
    with open(TABELLE, 'w', encoding='utf-8') as f:
        f.write(vorn + '\n'.join(z) + '\n')


def symmetrisch(maske):
    """Regel, die alle fünf Figuren gleich behandelt: eine Wahl je Lage (2^6 = 64 Regeln)."""
    return [maske >> LAGEN.index(l) & 1 for _, _, l in WEICHEN]


def lade_tabelle():
    if not os.path.exists(TABELLE):
        return None
    d = lade(TABELLE)
    erste = {int(k): v for k, v in d['erste'].items()}
    for n, m in erste.items():
        if m not in fortsetzungen(n):
            raise SystemExit('fortsetzung.yaml: %d → %d ist keine Fortsetzung von %d' % (n, m, n))
    return erste


# ---------------------------------------------------------------- Zählen

def eulertouren():
    """Zahl der Tabellen, bei denen die erste Empfehlung eine einzige Runde bildet.
    Jede solche Tabelle ist eine Eulertour im Weichen-Graphen (Knoten: Weichen, Kanten: Geschichten);
    nach dem BEST-Satz ist ihre Zahl die Zahl der aufspannenden Bäume zu einer Wurzel (alle Grade 2)."""
    knoten = {}
    for i, (v, h, _) in enumerate(WEICHEN):
        knoten[v] = knoten[h] = i                 # Geschichte n kommt in Weiche i an …
    # Kante: Geschichte n führt von der Weiche, in die sie mündet (als Fortsetzung), zur Weiche, aus der sie weist
    von = {}
    for i, (v, h, _) in enumerate(WEICHEN):
        for m in fortsetzungen(v):
            von[m] = i
    L = [[Fraction(0)] * 30 for _ in range(30)]
    for n in TRIPEL:
        u, w = von[n], knoten[n]
        L[u][u] += 1
        L[u][w] -= 1
    M = [r[1:] for r in L[1:]]
    det = Fraction(1)
    for i in range(29):
        p = next(r for r in range(i, 29) if M[r][i] != 0)
        if p != i:
            M[i], M[p] = M[p], M[i]; det = -det
        det *= M[i][i]
        for r in range(i + 1, 29):
            q = M[r][i] / M[i][i]
            if q:
                M[r] = [x - q * y for x, y in zip(M[r], M[i])]
    return int(det)


def statistik():
    print('Weichen: %d, Lagen (Klassen der Drehung): %s' % (len(WEICHEN), LAGEN))
    print('Tabellen insgesamt: 2^30 = %d' % 2 ** 30)
    print('davon erste Empfehlung eine Runde (BEST-Satz): %d' % eulertouren())
    print('Regeln nach Wendung (Reihenfolge je Wendung frei): 2^12 = 4096')
    print('davon jede Geschichte genau einmal erste Empfehlung: 64 (eine Wahl je Lage)')
    beste = []
    for m in range(64):
        e = tabelle_aus_bits(symmetrisch(m))
        r1, r2 = [len(r) for r in runden(e)], [len(r) for r in runden(zweite(e))]
        beste.append((max(r1) + max(r2), m, r1, r2))
    beste.sort(reverse=True)
    for s, m, r1, r2 in beste[:8]:
        print('  Regel %2d: erste %s, zweite %s' % (m, r1, r2))
    # Ausnahmen: kleinste Zahl Weichen, die man gegenüber einer der 64 Regeln umstellen muss
    for k in range(1, 5):
        loes = []
        for m in range(64):
            b = symmetrisch(m)
            for combo in itertools.combinations(range(30), k):
                bb = list(b)
                for i in combo:
                    bb[i] ^= 1
                if ok(tabelle_aus_bits(bb)):
                    loes.append((m, combo))
        print('mit %d Ausnahmen: %d Lösungen' % (k, len(loes)))
        if loes:
            regeln = sorted({m for m, _ in loes})
            print('  aus den Regeln', regeln)
            return loes
    return []


def suche(start=0, basis=None):
    """Lösung mit wenigen Ausnahmen: zufällige Suche ab einer symmetrischen Regel."""
    rnd = random.Random(start)
    while True:
        m = basis if basis is not None else rnd.randrange(64)
        b = symmetrisch(m)
        for k in range(4, 9):
            for _ in range(20000):
                bb = list(b)
                for i in rnd.sample(range(30), k):
                    bb[i] ^= 1
                if ok(tabelle_aus_bits(bb)):
                    return m, bb


def schreibe(bits, regel, kommentar=''):
    erste = tabelle_aus_bits(bits)
    aus = [i for i, (x, y) in enumerate(zip(bits, symmetrisch(regel))) if x != y]
    zeilen = ['# Reihenfolge der beiden Fortsetzungen („Weiter: Lies X oder Y.“), erzeugt mit',
              '# tools/fortsetzung.py. Je Geschichte die zuerst genannte Fortsetzung; die zweite ist die andere',
              '# der beiden möglichen (c-d-e bzw. c-e-d). Wer immer der ersten folgt, liest alle 60 Geschichten,',
              '# ebenso, wer immer der zweiten folgt. Austauschbar: jede andere Tabelle mit dieser Eigenschaft.',
              '# ' + kommentar if kommentar else '#',
              'regel: %d          # symmetrische Grundregel (eine von 64), siehe tools/fortsetzung.py' % regel,
              'ausnahmen: %s     # Weichen (Geschichtenpaare), an denen die Tabelle von der Regel abweicht'
              % [[WEICHEN[i][0], WEICHEN[i][1]] for i in aus],
              'erste:']
    zeilen += ['  %d: %d' % (n, erste[n]) for n in sorted(erste)]
    alt = open(TABELLE, encoding='utf-8').read() if os.path.exists(TABELLE) else ''
    if '\nweg2:' in alt:                     # Weg II unverändert übernehmen
        zeilen.append(alt[alt.index('\nweg2:') + 1:].rstrip('\n'))
    with open(TABELLE, 'w', encoding='utf-8') as f:
        f.write('\n'.join(zeilen) + '\n')
    print('geschrieben:', TABELLE)


def pruefe():
    erste = lade_tabelle()
    if erste is None:
        print('keine Tabelle'); return
    r1, r2 = runden(erste), runden(zweite(erste))
    print('erste Empfehlung:', [len(r) for r in r1], runde(erste))
    print('zweite Empfehlung:', [len(r) for r in r2], runde(zweite(erste)))
    w = lade_weg2()
    gut = len(r1) == len(r2) == 1
    if w:
        z = jahreszeiten()
        for name, f in (('Weg II, erste:', w[0]), ('Weg II, zweite:', w[1])):
            r = runden(f)
            gut = gut and len(r) == 1
            print(name, [len(x) for x in r], 'Jahreskosten', jahreskosten(f, z))
        print('Weg I zum Vergleich: Jahreskosten', jahreskosten(erste, z), jahreskosten(zweite(erste), z))
    sys.exit(0 if gut else 1)


# ---------------------------------------------------------------- Bilder

def zifferblatt(f):
    """TikZ: die 60 Geschichten wie Minuten auf einem Zifferblatt (1 oben, im Uhrzeigersinn), je zwölf in
    der Farbe dessen, der beginnt; ein Strich von jeder Geschichte zu ihrer ersten Empfehlung.
    Runden: schwarz die längste, rot die übrigen; grau gestrichelt, was in keiner Runde liegt."""
    r = 2.6
    rr = runden(f)
    farbe = {}
    for k, rd in enumerate(rr):
        for n in rd:
            farbe[n] = 'black' if k == 0 else 'red!75!black'
    out = ['\\begin{tikzpicture}[scale=0.42]',
           '\\draw[gray!40] (0,0) circle (%.2f);' % r]
    for n, m in sorted(f.items()):
        w1, w2 = 90 - (n - 1) * 6, 90 - (m - 1) * 6
        stil = farbe.get(n, 'gray!60, densely dashed') if farbe.get(n) and farbe.get(m) else 'gray!60, densely dashed'
        out.append('\\draw[%s, line width=0.4pt] (%d:%.2f) -- (%d:%.2f);' % (stil, w1, r, w2, r))
    for n in range(1, 61):
        w = 90 - (n - 1) * 6
        out.append('\\fill[%s] (%d:%.2f) circle (2.4pt);' % (EL[(n - 1) // 12], w, r))
        out.append('\\draw[gray!70, line width=0.2pt] (%d:%.2f) circle (2.4pt);' % (w, r))
        if n == 1 or n % 5 == 0:
            out.append('\\node[font=\\tiny] at (%d:%.2f) {%d};' % (w, r + 0.4, n))
    out.append('\\end{tikzpicture}')
    return '\n'.join(out)


def bisherige():
    """Bis Dezember 2026: die beiden Zuschauer in Kreisreihenfolge ab Holz."""
    out = {}
    for n, (a, b, c) in TRIPEL.items():
        d, e = rest((a, b, c))
        out[n] = NR[(c, d, e)]
    return out


def bilder():
    ziel = os.path.join(WURZEL, 'build', 'fantasy')
    os.makedirs(ziel, exist_ok=True)
    erste = lade_tabelle()
    regel = lade(TABELLE)['regel'] if erste else 56
    for name, f in (('bisher', bisherige()), ('regel', tabelle_aus_bits(symmetrisch(regel))), ('tabelle', erste)):
        if f:
            with open(os.path.join(ziel, 'zifferblatt-%s.tex' % name), 'w', encoding='utf-8') as d:
                d.write(zifferblatt(f) + '\n')
    zahlen()
    print('build/fantasy/zifferblatt-*.tex, build/fantasy/*/fortsetzung.tex')


def mal(n, sprache):
    """Zahlwort: 2 → „zweimal“ / “twice”; ab 21 in Ziffern."""
    if sprache == 'de':
        w = ('kein ein zwei drei vier fünf sechs sieben acht neun zehn elf zwölf dreizehn vierzehn fünfzehn sechzehn '
             'siebzehn achtzehn neunzehn zwanzig').split()
        return w[n] + 'mal' if n < len(w) else '%d-mal' % n
    w = ('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen '
         'seventeen eighteen nineteen twenty').split()
    return {1: 'once', 2: 'twice'}.get(n) or (w[n] if n < len(w) else str(n)) + ' times'


def zahlen():
    """Makros für das Kapitel „Die Pfade“, je Sprache: build/fantasy/<sprache>/fortsetzung.tex"""
    erste = lade_tabelle()
    if not erste:
        return
    d = lade(TABELLE)
    regel = d['regel']
    lagen = [l for i, l in enumerate(LAGEN) if regel >> i & 1]
    aus = d.get('ausnahmen', [])
    r1, r2 = runde(erste), runde(zweite(erste))
    for sp, und in (('de', 'und'), ('en', 'and')):
        def liste(xs):
            xs = list(xs)
            return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' %s ' % und + xs[-1]
        z = ['%% erzeugt von tools/fortsetzung.py aus daten/fantasy/fortsetzung.yaml',
             '\\newcommand{\\fsregel}{%d}' % regel,
             '\\newcommand{\\fslagen}{%s}' % liste('\\{%d,\\,%d\\}' % l for l in lagen),
             '\\newcommand{\\fsanzahl}{%d}' % len(aus),
             '\\newcommand{\\fsausnahmen}{%s}' % liste('%d/%d' % tuple(p) for p in aus),
             '\\newcommand{\\fsersterunde}{%s}' % ' → '.join(map(str, r1 + [r1[0]])),
             '\\newcommand{\\fszweiterunde}{%s}' % ' → '.join(map(str, r2 + [r2[0]]))]
        w = lade_weg2()
        if w:
            zt = jahreszeiten()
            def zurueck(f):
                return sum(1 for n, m in f.items() if None not in (zt[n][1], zt[m][0]) and (zt[m][0] - zt[n][1]) % 4 == 3)
            q1, q2 = runde(w[0]), runde(w[1])
            z += ['\\newcommand{\\fswegzweierste}{%s}' % ' → '.join(map(str, q1 + [q1[0]])),
                  '\\newcommand{\\fswegzweizweite}{%s}' % ' → '.join(map(str, q2 + [q2[0]]))]
            for name, tabellen in (('eins', (erste, zweite(erste))), ('zwei', w[:2])):
                for welche, f in zip(('erste', 'zweite'), tabellen):
                    z.append('\\newcommand{\\fsweg%szurueck%s}{%s}' % (name, welche, mal(zurueck(f), sp)))
        ziel = os.path.join(WURZEL, 'build', 'fantasy', sp)
        os.makedirs(ziel, exist_ok=True)
        with open(os.path.join(ziel, 'fortsetzung.tex'), 'w', encoding='utf-8') as f:
            f.write('\n'.join(z) + '\n')


C_QUELLE = r"""
#include <stdio.h>
SWITCHES
int main(void){
  unsigned long long n1=0,n2=0,nb=0; int f1[60],f2[60];
  for(int s=0;s<30;s++){f1[SW[s][0]]=SW[s][2];f1[SW[s][1]]=SW[s][3];f2[SW[s][0]]=SW[s][3];f2[SW[s][1]]=SW[s][2];}
  for(unsigned long long i=0;i<(1ULL<<30);i++){
    if(i){unsigned long long g=i^(i>>1),h=(i-1)^((i-1)>>1);int s=__builtin_ctzll(g^h),b=(g>>s)&1;
      f1[SW[s][0]]=SW[s][2+b];f1[SW[s][1]]=SW[s][3-b];f2[SW[s][0]]=SW[s][3-b];f2[SW[s][1]]=SW[s][2+b];}
    int x=f1[0],k=1;while(x){x=f1[x];k++;}int a=(k==60);
    x=f2[0];k=1;while(x){x=f2[x];k++;}int b=(k==60);
    n1+=a;n2+=b;nb+=a&&b;}
  printf("erste eine Runde: %llu\nzweite eine Runde: %llu\nbeide: %llu\n",n1,n2,nb);return 0;}
"""


def zaehle():
    """Zählt alle 2^30 Tabellen (Gray-Code, je Schritt eine Weiche umgestellt)."""
    import subprocess, tempfile
    sw = []
    for v, h, _ in WEICHEN:
        g, k = fortsetzungen(v)
        sw.append('{%d,%d,%d,%d}' % (v - 1, h - 1, g - 1, k - 1))
    # Geschichte 1 ist Knoten 0; die Schleife zählt Schritte bis zur Rückkehr
    quelle = C_QUELLE.replace('SWITCHES', 'static const int SW[30][4]={%s};' % ','.join(sw))
    with tempfile.TemporaryDirectory() as d:
        c, exe = os.path.join(d, 'z.c'), os.path.join(d, 'z')
        open(c, 'w').write(quelle)
        subprocess.run(['cc', '-O3', '-o', exe, c], check=True)
        subprocess.run([exe], check=True)


if __name__ == '__main__':
    befehl = sys.argv[1] if len(sys.argv) > 1 else 'pruefe'
    if befehl == 'pruefe':
        pruefe()
    elif befehl == 'statistik':
        statistik()
    elif befehl == 'suche':
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 0
        m, bits = suche(n)
        schreibe(bits, m, 'Zufallsstart %d' % n)
        pruefe()
    elif befehl == 'weg2':
        schreibe_weg2(*suche_weg2(int(sys.argv[2]) if len(sys.argv) > 2 else 240))
        pruefe()
    elif befehl == 'bilder':
        bilder()
    elif befehl == 'zaehle':
        zaehle()
