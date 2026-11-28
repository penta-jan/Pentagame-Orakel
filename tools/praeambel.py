"""Gemeinsame Hilfen: Präambel und Sprüche aus main.tex lesen."""
import os, re

WURZEL = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
MAIN = os.path.join(WURZEL, 'main.tex')


def zeilen():
    return open(MAIN, encoding='utf-8').read().split('\n')


def praeambel():
    """Präambel des Buchs ohne \\documentclass-Block und ohne \\pagestyle (bis vor \\begin{document})."""
    L = zeilen()
    ende = L.index('\\begin{document}')
    # Die ersten Zeilen wählen die Klasse (\ifdefined\druck … \fi); alles danach übernehmen.
    fi = next(i for i, l in enumerate(L[:ende]) if l.strip() == '\\fi')
    return [l for l in L[fi + 1:ende] if not l.startswith('\\pagestyle')]


def tripel():
    """Liste (Nr, A, B, C, Wendung, Titel) aller 60 Sprüche, in Buchreihenfolge."""
    t = re.findall(r'\\spruch\{(\d+)\}\{(\w+)\}\{(\w+)\}\{(\w+)\}\{([^}]*)\}\{([^}]*)\}',
                   open(MAIN, encoding='utf-8').read())
    assert len(t) == 60, len(t)
    return t
