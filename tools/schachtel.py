"""Erzeugt schachtel/schachtel.tex (einseitig) und schachtel/schachtel-zweiseitig.tex.

Die Gestaltung steht in tools/schachtel*.koerper.tex; hier kommt nur die Präambel des Buchs davor.
Maße, Versatz-Ausgleich (\\versatz) usw. in den .koerper.tex-Dateien ändern.
"""
import os
from praeambel import WURZEL, praeambel

hier = os.path.dirname(os.path.abspath(__file__))
for name in ('schachtel', 'schachtel-zweiseitig'):
    koerper = open(os.path.join(hier, name + '.koerper.tex'), encoding='utf-8').read()
    out = '\n'.join([r'\documentclass[12pt,paper=a4]{scrbook}'] + praeambel()) + '\n' + koerper
    open(os.path.join(WURZEL, 'schachtel', name + '.tex'), 'w', encoding='utf-8').write(out)
    print('schachtel/%s.tex geschrieben' % name)
