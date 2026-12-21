#!/usr/bin/env python3
"""Lesefolge für das Labyrinth: welche Geschichten der Lösungsweg buchstabiert.

Die 27 Zahlen am Lösungsweg zeigen auf Geschichten, deren Initialen den Spruch ergeben. Für fast jeden
Buchstaben gibt es mehrere Geschichten mit dieser Initiale. Gewählt wird die Folge, die sich der Reihe nach
am besten liest, nach denselben Maßen wie die Lesewege im Buch (tools/fortsetzung.py):

  1. Wer zuletzt gehandelt hat (c), beginnt die nächste Geschichte (a' = c).        Bruch: 10 Punkte
  2. Die Jahreszeiten (weg2: jahreszeiten): vom Ende der einen zum Anfang der nächsten
     gleiche oder nächste Jahreszeit 0, eine übersprungen 2, zurück 4, unbekannt 1.    je 1 Punkt
  3. Ist die nächste Geschichte sogar eine der Fortsetzungen aus Weg I oder Weg II
     (dieselben Personen wie im Buch), gibt es einen kleinen Bonus.                    -1 Punkt

    python3 labyrinth/lesefolge.py labyrinth/maske-de.json            # beste Folge zeigen
    python3 labyrinth/lesefolge.py labyrinth/maske-de.json --zahlen    # nur die 27 Nummern (für --route-numbers)

Braucht ortools und pyyaml; liest die Daten des Repositorys (daten/, build/fantasy/).
"""
import json
import os
import re
import sys

WURZEL = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(WURZEL, 'tools'))
import fortsetzung as F  # noqa: E402

FIGUR = ['Bäuerin', 'Schmied', 'Abt', 'Ritter', 'Müllerin']  # Holz, Feuer, Erde, Metall, Wasser
BRUCH, BONUS = 10, 1


def titel(sprache):
    p = os.path.join(WURZEL, 'build', 'fantasy', 'de', 'kapitel.md')  # Titel deutsch (en hat keine .md)
    t = {}
    for z in open(p, encoding='utf-8'):
        m = re.match(r'## (\d+) · (.*)', z)
        if m:
            t[int(m.group(1))] = m.group(2).strip()
    return t


def kosten(m, n, zeiten):
    """Übergang von Geschichte m zu Geschichte n: (Bruch?, Jahreskosten, Bonus?)."""
    a, b, c = F.TRIPEL[m]
    bruch = F.TRIPEL[n][0] != c
    e, s = zeiten.get(m, (None, None))[1], zeiten.get(n, (None, None))[0]
    jahr = 1 if e is None or s is None else F.KOSTEN[(s - e) % 4]
    bonus = n in F.fortsetzungen(m) or n in F.fortsetzungen2(m)
    return bruch, jahr, bonus


def beste_folge(buchstaben, spruch, sekunden=60):
    from ortools.sat.python import cp_model
    zeiten = F.jahreszeiten()
    want = [ch for ch in spruch.upper().replace('Ä', 'AE').replace('Ö', 'OE').replace('Ü', 'UE')
            .replace('ß', 'SS') if ch.isalpha()]
    kand = [[n for n in range(1, 61) if buchstaben[n - 1].upper() == ch] for ch in want]
    m = cp_model.CpModel()
    x = [{n: m.NewBoolVar(f'x{p}_{n}') for n in kand[p]} for p in range(len(want))]
    for p in range(len(want)):
        m.AddExactlyOne(x[p].values())
    for n in range(1, 61):  # jede Geschichte höchstens einmal
        vs = [x[p][n] for p in range(len(want)) if n in x[p]]
        if len(vs) > 1:
            m.AddAtMostOne(vs)
    # Weg durch die Schichten: ein Schritt je Paar benachbarter Stellen, Fluss erhalten
    ziel = []
    for p in range(len(want) - 1):
        t = {}
        for i in kand[p]:
            for j in kand[p + 1]:
                if i == j:
                    continue
                t[i, j] = v = m.NewBoolVar('')
                bruch, jahr, bonus = kosten(i, j, zeiten)
                ziel.append((BRUCH * bruch + jahr - BONUS * bonus) * v)
        for i in kand[p]:
            m.Add(sum(v for (a, _), v in t.items() if a == i) == x[p][i])
        for j in kand[p + 1]:
            m.Add(sum(v for (_, b), v in t.items() if b == j) == x[p + 1][j])
    m.Minimize(sum(ziel))
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = sekunden
    s.parameters.num_workers = 2
    st = s.Solve(m)
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        sys.exit('keine Folge gefunden')
    folge = [next(n for n, v in x[p].items() if s.Value(v)) for p in range(len(want))]
    return folge, st == cp_model.OPTIMAL


def bericht(folge, sprache, zeiten):
    T = titel(sprache)
    zs = lambda v: '?' if v is None else F.ZEITEN[v]
    brueche = jahr = bonus = 0
    for k, n in enumerate(folge):
        a, b, c = F.TRIPEL[n]
        za, ze = zeiten.get(n, (None, None))
        note = ''
        if k:
            br, j, bo = kosten(folge[k - 1], n, zeiten)
            brueche += br; jahr += j; bonus += bo
            note = ('  BRUCH' if br else '') + (f'  Jahr+{j}' if j else '') + ('  (Fortsetzung wie im Buch)' if bo else '')
        print(f'{k + 1:2d}. {n:2d} {T.get(n, ""):<22} {FIGUR[a]}→{FIGUR[b]}→{FIGUR[c]:<9} '
              f'{zs(za)}–{zs(ze)}{note}')
    print(f'Brüche „c beginnt“: {brueche}, Jahreskosten: {jahr}, Fortsetzungen wie im Buch: {bonus}')
    return brueche, jahr, bonus


if __name__ == '__main__':
    maske = json.load(open(sys.argv[1], encoding='utf-8'))
    sprache = 'en' if maske['saying'].lower().startswith('the') else 'de'
    sek = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--sekunden=")), 60))
    folge, optimal = beste_folge(maske["letters"], maske["saying"], sek)
    if '--zahlen' in sys.argv:
        print(','.join(map(str, folge)))
    else:
        print(f'{maske["saying"]} ({"optimal" if optimal else "beste gefundene"} Folge)')
        bericht(folge, sprache, F.jahreszeiten())
        print('\nZum Vergleich, bisherige Maske:')
        bericht(maske['route_numbers'], sprache, F.jahreszeiten())
