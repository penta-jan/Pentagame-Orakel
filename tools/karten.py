"""Erzeugt cards.tex: die 60 Tripel-Karten (39 x 60 mm, 3 Bögen A4 quer, Schnittmarken am Rand)."""
import os
from praeambel import WURZEL, praeambel, tripel

KOERPER = r'''
\usepackage[paperwidth=297mm,paperheight=210mm,margin=0pt,nohead,nofoot]{geometry}
\pagestyle{empty}
% Kartenraster: 7 Spalten x 3 Reihen, Karte 39 mm x 60 mm
\newlength{\kw}\setlength{\kw}{39mm}
\newlength{\kh}\setlength{\kh}{60mm}
\newlength{\xo}\setlength{\xo}{12mm}
\newlength{\yo}\setlength{\yo}{15mm}
\newsavebox{\kartebox}
\newcommand{\karte}[8]{% #1 Spalte, #2 Reihe, #3 Nr, #4-6 Elemente, #7 Wendung, #8 Titel
  \sbox{\kartebox}{\parbox[c][\kh][c]{\kw}{\centering
    {\LARGE\bfseries #3}\par\vspace{1.2mm}
    {\setlength{\textwidth}{113.85mm}\resizebox{31mm}{!}{\tripelbrett{#4}{#5}{#6}{\tripelmuster#7\endtripelmuster}}}\par\vspace{1.5mm}
    \mycombination[0.62em]{#4}{#5}{#6}\par\vspace{1.8mm}
    {\small\bfseries #8}\par}}%
  \begin{tikzpicture}[remember picture,overlay]
    \node[anchor=north west,inner sep=0pt] at ([xshift=\xo+#1\kw, yshift=-\yo-#2\kh]current page.north west) {\usebox{\kartebox}};
  \end{tikzpicture}}
\newcommand{\schnittmarken}{%
  \begin{tikzpicture}[remember picture,overlay,line width=0.3pt]
    \foreach \i in {0,...,7}{% senkrechte Schnitte: Marken oben und unten
      \draw ([xshift=\xo+\i\kw, yshift=-5mm]current page.north west) -- ++(0,-8.5mm);
      \draw ([xshift=\xo+\i\kw, yshift=5mm]current page.south west) -- ++(0,8.5mm);}
    \foreach \j in {0,...,3}{% waagrechte Schnitte: Marken links und rechts
      \draw ([xshift=6mm, yshift=-\yo-\j\kh]current page.north west) -- ++(4.5mm,0);
      \draw ([xshift=-6mm, yshift=-\yo-\j\kh]current page.north east) -- ++(-4.5mm,0);}
  \end{tikzpicture}}
\begin{document}'''

out = [r'\documentclass[12pt,paper=a4,paper=landscape]{scrbook}'] + praeambel() + [KOERPER]
for k, (n, a, b, c, w, t) in enumerate(tripel()):
    if k % 21 == 0:
        if k:
            out.append(r'\clearpage')
        out.append(r'\null\schnittmarken')
    i = k % 21
    out.append(r'\karte{%d}{%d}{%s}{%s}{%s}{%s}{%s}{%s}' % (i % 7, i // 7, n, a, b, c, w, t))
out.append(r'\end{document}')
open(os.path.join(WURZEL, 'cards.tex'), 'w', encoding='utf-8').write('\n'.join(out))
print('cards.tex geschrieben')
