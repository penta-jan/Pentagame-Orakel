#!/usr/bin/env python3
"""Alphabetisches Register aus dem Eintragsverzeichnis <job>.ver.

Aufruf zwischen den beiden XeLaTeX-Läufen:  python3 tools/register.py <job> <sprache>
Liest alle \\verzeile{Nummer}{Titel}{Ziel}{Seite} und schreibt <job>.reg: nach dem ersten Wort
hinter dem Artikel sortiert („Brennen, das“), unter Buchstaben gruppiert.
"""
import re
import sys
import unicodedata

ARTIKEL = {'de': ['Der', 'Die', 'Das'], 'en': ['The', 'A', 'An']}


def zerlege(text):
    """Argumente in geschweiften Klammern, mit Verschachtelung."""
    args, tiefe, start = [], 0, None
    for i, ch in enumerate(text):
        if ch == '{':
            if tiefe == 0:
                start = i + 1
            tiefe += 1
        elif ch == '}':
            tiefe -= 1
            if tiefe == 0:
                args.append(text[start:i])
    return args


def schluessel(s):
    s = re.sub(r'\\[a-zA-Z]+\s*', '', s).replace('{', '').replace('}', '')
    s = s.replace('ß', 'ss')
    s = unicodedata.normalize('NFKD', s)
    return ''.join(c for c in s if not unicodedata.combining(c)).casefold()


def main():
    job, sprache = sys.argv[1], sys.argv[2]
    eintraege = []
    try:
        zeilen = open(job + '.ver', encoding='utf-8').read().splitlines()
    except FileNotFoundError:
        zeilen = []
    for z in zeilen:
        if not z.startswith('\\verzeile'):
            continue
        nr, titel, ziel, seite = zerlege(z)[:4]
        wort = titel.split(' ', 1)
        if len(wort) == 2 and wort[0] in ARTIKEL[sprache]:
            anzeige = '%s, %s' % (wort[1], wort[0].lower())
            key = wort[1]
        else:
            anzeige, key = titel, titel
        eintraege.append((schluessel(key), anzeige, nr, ziel, seite))
    eintraege.sort(key=lambda e: (e[0], e[4]))
    aus, buchstabe = [], None
    for key, anzeige, nr, ziel, seite in eintraege:
        b = key[:1].upper()
        if b != buchstabe:
            aus.append('\\verzkapitel{%s}' % b)
            buchstabe = b
        aus.append('\\verzeile{%s}{%s}{%s}{%s}' % (nr, anzeige, ziel, seite))
    open(job + '.reg', 'w', encoding='utf-8').write('\n'.join(aus) + '\n')


if __name__ == '__main__':
    main()
