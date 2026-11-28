"""Gemeinsame Hilfen für die Erzeuger: Präambel des Buchs und Daten aus daten/<sprache>/*.yaml."""
import os
import yaml

WURZEL = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))


def praeambel(sprache='de'):
    """Zeilen, die die Präambel des Buchs einbinden (Makros, Schriften, Farben, Oberflächentexte).

    Setzt voraus, dass build/<sprache>/oberflaeche.tex erzeugt ist (python3 tools/buch.py <sprache>).
    """
    return ['\\newcommand{\\sprache}{%s}' % sprache, '\\input{tex/praeambel}']


def daten(name, sprache='de'):
    with open(os.path.join(WURZEL, 'daten', sprache, name + '.yaml'), encoding='utf-8') as f:
        return yaml.safe_load(f)


def tripel(sprache='de'):
    """Liste (Nr, A, B, C, 'Wendung Name', Titel) aller 60 Tripel, nach Nummer."""
    T = daten('tripel', sprache)
    W = daten('wendungen', sprache)
    out = []
    for n in sorted(T, key=int):
        t = T[n]
        a, b, c = t['elemente']
        out.append((str(n), a, b, c, '%s %s' % (t['wendung'], W[t['wendung']]['name']), t['titel']))
    assert len(out) == 60
    return out
