#!/usr/bin/env python3
"""Fortsetzungen der Fantasy-Geschichten: „Wie geht es weiter? Lies X oder Y.“

Regel des Inhalts: Wer zuletzt gehandelt hat (c), beginnt die nächste Geschichte mit den beiden,
die zugesehen haben (d, e). Die beiden Empfehlungen sind also immer c-d-e und c-e-d. Offen ist nur,
welche zuerst genannt wird. Diese Reihenfolge steht in daten/fantasy/fortsetzung.yaml und ist so
gewählt, dass, wer immer der ersten folgt, alle 60 Geschichten liest, und ebenso, wer immer der zweiten folgt.

    python3 tools/fortsetzung.py pruefe        # Tabelle prüfen: Runden der ersten und zweiten Empfehlung
    python3 tools/fortsetzung.py suche [n]     # neue Tabelle mit möglichst wenigen Ausnahmen (Zufallsstart n)
    python3 tools/fortsetzung.py statistik     # Zahlen für den Anhang (Regeln, Ausnahmen, Lösungen)
    python3 tools/fortsetzung.py bilder        # Zifferblätter für den Anhang: build/fantasy/zifferblatt-*.tex
    python3 tools/fortsetzung.py zaehle        # alle 2^30 Tabellen durchzählen (C, gcc; etwa zwei Minuten)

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
    zeilen = ['# Reihenfolge der beiden Fortsetzungen („Wie geht es weiter? Lies X oder Y.“), erzeugt mit',
              '# tools/fortsetzung.py. Je Geschichte die zuerst genannte Fortsetzung; die zweite ist die andere',
              '# der beiden möglichen (c-d-e bzw. c-e-d). Wer immer der ersten folgt, liest alle 60 Geschichten,',
              '# ebenso, wer immer der zweiten folgt. Austauschbar: jede andere Tabelle mit dieser Eigenschaft.',
              '# ' + kommentar if kommentar else '#',
              'regel: %d          # symmetrische Grundregel (eine von 64), siehe tools/fortsetzung.py' % regel,
              'ausnahmen: %s     # Weichen (Geschichtenpaare), an denen die Tabelle von der Regel abweicht'
              % [[WEICHEN[i][0], WEICHEN[i][1]] for i in aus],
              'erste:']
    zeilen += ['  %d: %d' % (n, erste[n]) for n in sorted(erste)]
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
    sys.exit(0 if len(r1) == len(r2) == 1 else 1)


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
    out = ['\\begin{tikzpicture}[scale=0.56]',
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


def zahlen():
    """Makros für den Anhang, je Sprache: build/fantasy/<sprache>/fortsetzung.tex"""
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
    elif befehl == 'bilder':
        bilder()
    elif befehl == 'zaehle':
        zaehle()
