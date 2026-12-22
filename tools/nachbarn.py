#!/usr/bin/env python3
"""Nachbarn, Inverse und Pfade im Haus der 60 Tripel: rechnet nach, was in den Kapiteln
„Die Nachbarn“ und „Die Pfade“ steht, und schreibt den Rundgang nach tex/rundgang.tex.

    python3 tools/nachbarn.py       # prüfen und schreiben

Ein Tripel (a, b, c) ist ein Raum: a von links nach rechts, b von unten nach oben, c von hinten nach vorne.
"""
import os
from collections import Counter, deque

from buch import EL, WENDUNG, WURZEL, inverse_wendung, lade, nachbarn, DREIECK
from fortsetzung import lade_weg2

# Der Rundgang: alle 60 Räume, bei jedem Schritt ändert sich nur ein Element; Stockwerk für Stockwerk.
# Unter den gefundenen Wegen einer mit wenigen Richtungswechseln; nur einmal geht er über einen Raum hinweg.
RUNDGANG = [17, 18, 16, 35, 44, 45, 50, 49, 43, 34, 36, 51,
            57, 55, 56, 47, 28, 29, 30, 48, 46, 1, 2, 3,
            9, 14, 41, 40, 8, 7, 13, 58, 59, 60, 42, 15,
            21, 20, 52, 54, 53, 26, 27, 25, 19, 10, 11, 12,
            5, 6, 4, 23, 32, 33, 31, 22, 37, 38, 39, 24]


def main():
    T = {int(k): v for k, v in lade('de', 'tripel').items()}
    ort = {n: tuple(EL.index(x) for x in t['elemente']) for n, t in T.items()}
    nr = {v: k for k, v in ort.items()}
    N = {n: [nr[tuple(EL.index(x) for x in e)] for e in nachbarn(T[n]['elemente'])] for n in T}
    inv = {n: nr[o[::-1]] for n, o in ort.items()}
    # sechs verschiedene Nachbarn, gegenseitig; + und − heben einander auf
    for n in N:
        assert len(set(N[n])) == 6 and all(n in N[m] for m in N[n])
        assert all(N[N[n][2 * i + 1]][2 * i] == n for i in range(3))
        assert inv[n] != n and inv[inv[n]] == n and ort[inv[n]][1] == ort[n][1]
        assert T[inv[n]]['wendung'] == inverse_wendung(T[n]['wendung'])

    def abstand(s):
        d, q = {s: 0}, deque([s])
        while q:
            x = q.popleft()
            for y in N[x]:
                if y not in d:
                    d[y] = d[x] + 1
                    q.append(y)
        return d
    A = {n: abstand(n) for n in N}
    assert max(max(d.values()) for d in A.values()) == 4
    assert all(A[n][inv[n]] == 3 for n in N)
    assert all(DREIECK[w] == DREIECK[inverse_wendung(w)] and inverse_wendung(w) != w for w in WENDUNG)
    for b in range(5):      # jedes Stockwerk: zwölf Räume, jede Wendung einmal
        assert len({T[n]['wendung'] for n in T if ort[n][1] == b}) == 12
    # Rundgang
    assert sorted(RUNDGANG) == sorted(T)
    assert all(y in N[x] for x, y in zip(RUNDGANG, RUNDGANG[1:] + RUNDGANG[:1]))
    assert all(len({ort[n][1] for n in RUNDGANG[i:i + 12]}) == 1 for i in range(0, 60, 12))
    # Fortsetzungen: c-b-x zwei Schritte weit und auf demselben Stockwerk, c-x-b drei Schritte und auf einem anderen
    for f in lade_weg2():
        weg = [1]
        while len(weg) < 60:
            weg.append(f[weg[-1]])
        assert sorted(weg) == sorted(T) and f[weg[-1]] == 1
        art, laeufe, lauf = Counter(), [], 0
        for x in weg:
            y = f[x]
            gleich = ort[x][1] == ort[y][1]
            assert ort[y][0] == ort[x][2] and A[x][y] == (2 if gleich else 3) and A[inv[x]][y] == (1 if gleich else 2)
            art[gleich] += 1
        for x in weg:       # ganze Stockwerke am Stück
            if ort[x][1] != ort[weg[weg.index(x) - 1]][1]:
                y, lauf = x, 1
                while ort[f[y]][1] == ort[x][1]:
                    y, lauf = f[y], lauf + 1
                laeufe.append((lauf, EL[ort[x][1]]))
        print('Runde: %d Schritte auf demselben Stockwerk, %d mit Wechsel; längste Aufenthalte %s' % (
            art[True], art[False], sorted(laeufe, reverse=True)[:4]))

    z = ['% Erzeugt von tools/nachbarn.py – nicht von Hand ändern. Rundgang durch das Haus der 60 Tripel.']
    for b in range(5):
        p = [ort[n] for n in RUNDGANG[12 * b:12 * b + 12]]
        w = '\\draw (%d.5,%d.5,%d)' % (p[0][0], p[0][2], b)
        for u, v in zip(p, p[1:]):
            k = 0 if u[2] == v[2] else 2
            ueber = any((lambda q: tuple(q) in nr)([m if i == k else u[i] for i in range(3)])
                        for m in range(min(u[k], v[k]) + 1, max(u[k], v[k])))
            w += ('to[bend left=13]' if ueber else '--') + '(%d.5,%d.5,%d)' % (v[0], v[2], b)
        z.append('\\expandafter\\def\\csname hausweg%d\\endcsname{%s;}' % (b, w))
        if b < 4:
            z.append('\\expandafter\\def\\csname haustreppe%d\\endcsname{\\draw[hausnachbar,line width=1.5pt,shorten <=5pt] (%d.5,%d.5,%d)--(%d.5,%d.5,%d);}' % (
                b, p[-1][0], p[-1][2], b, p[-1][0], p[-1][2], b + 1))
    for b in range(5):
        z.append('\\expandafter\\def\\csname rundgang%d\\endcsname{%s}' % (
            b, ' → '.join('\\hyperlink{spruch:%d}{%d}' % (n, n) for n in RUNDGANG[12 * b:12 * b + 12])))
    with open(os.path.join(WURZEL, 'tex', 'rundgang.tex'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(z) + '\n')


if __name__ == '__main__':
    main()
