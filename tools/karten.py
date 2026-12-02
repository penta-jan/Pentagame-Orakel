"""Erzeugt die 60 Tripel-Karten (39 x 60 mm, 3 Bögen A4 quer, Schnittmarken am Rand):

  cards.tex         Vorderseiten
  cards-back.tex    Rückseiten: je ein QR-Code, der die Klang-App mit dem Tripel der Vorderseite öffnet
                    (https://orakel.pentagame.org/#holz-feuer-erde). Spalten gespiegelt, damit jede Rückseite
                    nach dem Wenden um die kurze Kante hinter ihrer Vorderseite liegt.
  cards-duplex.tex  Vorder- und Rückseiten abwechselnd (aus cards.pdf und cards-back.pdf), für zweiseitigen Druck.
"""
import os
from praeambel import WURZEL, praeambel, tripel

APP = 'https://orakel.pentagame.org/'
# Versatz der Rückseiten in mm, falls der Drucker beim Wenden verschiebt (positiv: nach rechts bzw. nach unten)
VERSATZ_X, VERSATZ_Y = 0, 0

RASTER = r'''
\usepackage[paperwidth=297mm,paperheight=210mm,margin=0pt,nohead,nofoot]{geometry}
\pagestyle{empty}
% Kartenraster: 7 Spalten x 3 Reihen, Karte 39 mm x 60 mm
\newlength{\kw}\setlength{\kw}{39mm}
\newlength{\kh}\setlength{\kh}{60mm}
\newlength{\xo}\setlength{\xo}{12mm}
\newlength{\yo}\setlength{\yo}{15mm}
\newsavebox{\kartebox}
\newcommand{\schnittmarken}{%
  \begin{tikzpicture}[remember picture,overlay,line width=0.3pt]
    \foreach \i in {0,...,7}{% senkrechte Schnitte: Marken oben und unten
      \draw ([xshift=\xo+\i\kw, yshift=-5mm]current page.north west) -- ++(0,-8.5mm);
      \draw ([xshift=\xo+\i\kw, yshift=5mm]current page.south west) -- ++(0,8.5mm);}
    \foreach \j in {0,...,3}{% waagrechte Schnitte: Marken links und rechts
      \draw ([xshift=6mm, yshift=-\yo-\j\kh]current page.north west) -- ++(4.5mm,0);
      \draw ([xshift=-6mm, yshift=-\yo-\j\kh]current page.north east) -- ++(-4.5mm,0);}
  \end{tikzpicture}}
\newcommand{\setzen}[2]{% #1 Spalte, #2 Reihe: \kartebox an ihren Platz im Raster
  \begin{tikzpicture}[remember picture,overlay]
    \node[anchor=north west,inner sep=0pt] at ([xshift=\xo+#1\kw, yshift=-\yo-#2\kh]current page.north west) {\usebox{\kartebox}};
  \end{tikzpicture}}'''

VORNE = r'''
\newcommand{\karte}[8]{% #1 Spalte, #2 Reihe, #3 Nr, #4-6 Elemente, #7 Wendung, #8 Titel
  \sbox{\kartebox}{\parbox[c][\kh][c]{\kw}{\centering
    {\LARGE\bfseries #3}\par\vspace{1.2mm}
    {\setlength{\textwidth}{113.85mm}\resizebox{31mm}{!}{\tripelbrett{#4}{#5}{#6}{\tripelmuster#7\endtripelmuster}}}\par\vspace{1.5mm}
    \mycombination[0.62em]{#4}{#5}{#6}\par\vspace{1.8mm}
    {\small\bfseries #8}\par}}%
  \setzen{#1}{#2}}
\begin{document}'''

# Rückseite: nichts, was das Tripel verrät (Karten lassen sich verdeckt ziehen), nur der QR-Code zur App
HINTEN = r'''
\usepackage[forget]{qrcode}
\newcommand{\rueck}[3]{% #1 Spalte, #2 Reihe, #3 Adresse (# als \#)
  \sbox{\kartebox}{\parbox[c][\kh][c]{\kw}{\centering
    {\footnotesize\bfseries Pentagame-Orakel}\par\vspace{4mm}
    \qrcode[height=27mm,level=M]{#3}\par\vspace{4mm}
    {\scriptsize Scannen: Tripel hören}\par\vspace{0.8mm}
    {\scriptsize\color{black!60}orakel.pentagame.org}\par}}%
  \setzen{#1}{#2}}
\setlength{\xo}{\dimexpr\xo+VXmm\relax}\setlength{\yo}{\dimexpr\yo+VYmm\relax}% Versatz der Rückseiten
\begin{document}'''


def seiten(befehl):
    """Zeilen für 3 Bögen à 21 Karten; befehl(i, n, a, b, c, w, t) gibt die Zeile der Karte an Platz i."""
    out = []
    for k, karte in enumerate(tripel()):
        if k % 21 == 0:
            if k:
                out.append(r'\clearpage')
            out.append(r'\null\schnittmarken')
        out.append(befehl(k % 21, *karte))
    return out + [r'\end{document}']


def schreibe(name, zeilen):
    open(os.path.join(WURZEL, name), 'w', encoding='utf-8').write('\n'.join(zeilen))
    print(name + ' geschrieben')


kopf = [r'\documentclass[12pt,paper=a4,paper=landscape]{scrbook}'] + praeambel() + [RASTER]

schreibe('cards.tex', kopf + [VORNE] + seiten(
    lambda i, n, a, b, c, w, t: r'\karte{%d}{%d}{%s}{%s}{%s}{%s}{%s}{%s}' % (i % 7, i // 7, n, a, b, c, w, t)))

# Spalte gespiegelt (6 - Spalte), Reihe gleich: Wenden um die kurze Kante
schreibe('cards-back.tex', kopf + [HINTEN.replace('VX', str(VERSATZ_X)).replace('VY', str(VERSATZ_Y))] + seiten(
    lambda i, n, a, b, c, w, t: r'\rueck{%d}{%d}{%s\#%s}' % (6 - i % 7, i // 7, APP, '-'.join(x.lower() for x in (a, b, c)))))


# Justierbogen: misst, wie weit der Drucker die Rückseite gegenüber der Vorderseite verschiebt.
# Vorderseite: Linienkreuze; Rückseite (gespiegelt, wie die Karten): Skalen in mm. Gegen das Licht gehalten
# zeigt die Linie der Vorderseite auf der Skala direkt den Wert für VERSATZ_X bzw. VERSATZ_Y.
# Die Kreuze liegen spiegelsymmetrisch (x und 297 - x), die Rückseite trägt deshalb dieselben Stellen.
KREUZE = (50, 148.5, 247)   # weit genug vom Rand, den viele Drucker nicht bedrucken
MITTE_Y = 105


def justier_vorne():
    z = [r'\null\begin{tikzpicture}[remember picture,overlay,x=1mm,y=-1mm,shift={(current page.north west)},line width=0.4pt]',
         r'\node[anchor=north west,text width=170mm,align=left,font=\small] at (20,14) {\textbf{Justierbogen, Vorderseite.} '
         r'Zweiseitig drucken wie die Karten: Wenden um die kurze Kante, tatsächliche Größe (100\,\%). '
         r'Dann die Rückseite lesen.};',
         r'\draw (20,190) -- (120,190); \draw (20,188) -- (20,192); \draw (120,188) -- (120,192);',
         r'\node[anchor=west,font=\footnotesize] at (124,190) {Diese Linie ist 100\,mm lang. Ist sie kürzer oder länger, verkleinert oder vergrößert der Drucker.};']
    for x in KREUZE:
        z.append(r'\draw (%s,%d) -- (%s,%d); \draw (%s,%d) -- (%s,%d);' % (x, MITTE_Y - 40, x, MITTE_Y + 40, x - 25, MITTE_Y, x + 25, MITTE_Y))
    return z + [r'\end{tikzpicture}']


def justier_hinten():
    z = [r'\null\begin{tikzpicture}[remember picture,overlay,x=1mm,y=-1mm,shift={(current page.north west)},line width=0.3pt]',
         r'\node[anchor=north west,text width=257mm,align=left,font=\small] at (20,14) {\textbf{Justierbogen, Rückseite.} '
         r'Gegen das Licht halten, diese Seite zu dir. Wo die \emph{senkrechte} Linie der Vorderseite die \emph{waagrechte} Skala kreuzt, '
         r'steht der Wert für \texttt{VERSATZ\_X}; wo die \emph{waagrechte} Linie die \emph{senkrechte} Skala kreuzt, der für \texttt{VERSATZ\_Y} '
         r'(in mm, halbe Striche schätzen). Es zählt die mittlere Skala. Zeigen links und rechts deutlich andere Werte, '
         r'verkleinert der Drucker: dann „Tatsächliche Größe“ bzw. 100\,\% wählen.};']
    for x in KREUZE:
        yh, xv = MITTE_Y - 22, x + 15                       # waagrechte Skala über der Mitte, senkrechte rechts daneben
        for u in range(-15, 16):
            lang = 3.5 if u % 5 == 0 else 2
            z.append(r'\draw (%s,%s) -- ++(0,%s); \draw (%s,%s) -- ++(%s,0);' % (x + u, yh, -lang, xv, MITTE_Y + u, lang))
            if u % 5 == 0:
                t = '0' if u == 0 else ('+%d' % u if u > 0 else '$-$%d' % -u)
                z.append(r'\node[font=\tiny,anchor=south] at (%s,%s) {%s}; \node[font=\tiny,anchor=west] at (%s,%s) {%s};'
                         % (x + u, yh - 4, t, xv + 4.5, MITTE_Y + u, t))
        z.append(r'\draw (%s,%s) -- (%s,%s); \draw (%s,%s) -- (%s,%s);' % (x - 15, yh, x + 15, yh, xv, MITTE_Y - 15, xv, MITTE_Y + 15))
    return z + [r'\end{tikzpicture}']


schreibe('cards-justieren.tex', kopf + [r'\begin{document}'] + justier_vorne() + [r'\clearpage'] + justier_hinten() + [r'\end{document}'])

schreibe('cards-duplex.tex', [
    r'\documentclass{article}',
    r'\usepackage[paperwidth=297mm,paperheight=210mm,margin=0pt]{geometry}',
    r'\usepackage{pdfpages}',
    r'% Vorder- und Rückseiten abwechselnd; zweiseitig drucken, Wenden um die kurze Kante, 100 %',
    r'\begin{document}'] + [r'\includepdf[pages=%d,noautoscale]{cards}' % s + '\n' + r'\includepdf[pages=%d,noautoscale]{cards-back}' % s
                            for s in (1, 2, 3)] + [r'\end{document}'])
