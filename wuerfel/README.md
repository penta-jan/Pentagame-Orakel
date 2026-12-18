# Pentagame-Orakel-W20

Ein Zwanzigflächner (Ikosaeder), dessen 30 Kanten in den fünf Farben der Wu-Xing-Elemente eingefärbt sind. Ein einziger Wurf ergibt eines der 60 Tripel des *Pentagame-Orakels*, und jedes Tripel ist gleich wahrscheinlich.

![Vorschau](vorschau.png)

## So wird gelesen

1. Würfeln.
2. Auf die **obere Fläche** schauen. Ihre drei Kanten haben drei verschiedene Farben.
3. Mit der Kante beginnen, die dir **am nächsten** liegt. Zeigt eine Ecke genau auf dich, beginne mit der Kante links von dieser Ecke.
4. Die drei Farben **im Uhrzeigersinn** lesen: erstes, zweites, drittes Element. Das ist das Tripel.

Farben: Grün = Holz, Rot = Feuer, Gelb = Erde, Weiß = Metall, Blau = Wasser.

## Warum das funktioniert

- Die 30 Kanten zerfallen in fünf Klassen zu je sechs Kanten. Jede Klasse besteht aus drei Paaren gegenüberliegender Kanten, deren Achsen senkrecht aufeinander stehen. Jede Klasse bekommt eine Farbe.
- Dann hat jede der 20 Flächen drei verschiedene Kantenfarben, und jede der 12 Ecken berührt alle fünf Farben.
- Jede Dreierkombination von Farben liegt auf genau zwei gegenüberliegenden Flächen, dort mit entgegengesetztem Drehsinn.
- 20 Flächen × 3 Anfangskanten = 60 Lesarten, und das sind genau die 60 geordneten Tripel aus fünf Elementen, jedes einmal. (Nachgerechnet.)
- Mathematisch: Die 60 Lagen, in denen der Würfel landen kann, sind die 60 Drehungen des Ikosaeders, die Gruppe A₅. Dieselbe Gruppe ordnet die 60 Tripel des Orakels.
- Welche Farbklasse welches Element bekommt, ist frei; jede Zuordnung ergibt alle 60 Tripel.

## Dateien

- `pentagame-w20.scad`: OpenSCAD-Quelle mit allen Maßen als Parameter
- `w20-koerper.stl`: der Würfelkörper mit Rillen an den Kanten
- `w20-farbe0.stl` … `w20-farbe4.stl`: die Kantenleisten je Farbe (0 Holz, 1 Feuer, 2 Erde, 3 Metall, 4 Wasser), passgenau in die Rillen
- `vorschau.png`: Ansicht von zwei Seiten

Standardmaße: Kantenlänge 14 mm (etwa 21 mm von Fläche zu Fläche, wie ein üblicher W20), Leistenbreite 1,2 mm auf jeder Fläche, Leisten enden 2,6 mm vor den Ecken, Ecken leicht gerundet.

## Drucken

**Mehrfarbig (Mehrfarbdrucker oder Werkzeugwechsler):** Alle sechs STL-Dateien als **ein Objekt mit sechs Teilen** in den Slicer laden (PrusaSlicer, Bambu Studio, OrcaSlicer: Körper laden, dann „Teil hinzufügen“ für jede Farbe). Die Teile liegen schon richtig zueinander, nicht verschieben. Körper in Grau oder Schwarz, Leisten in Grün, Rot, Gelb, Weiß, Blau. Alles aus demselben Material drucken, damit der Würfel ausgewogen bleibt.

**Einfarbig und bemalt:** Nur `w20-koerper.stl` drucken. Die Rillen an den Kanten mit Acrylfarbe oder Lackstift ausmalen. Die Zuordnung der Kanten zeigt `vorschau.png`; genauer ist die farbige Vorschau in OpenSCAD (`teil = "vorschau"`).

Druckhinweise: Auf eine Fläche stellen, Stützen meist unnötig; 100 % Füllung oder dicke Wände, damit der Würfel fair rollt. Kleine Nachbearbeitung der Ecken genügt.

## Die Herausforderung

Die Vorlage ist funktional, aber schlicht. Offen sind zum Beispiel:
- schönere Leisten (eingelegt bündig statt Rillen, oder erhabene Kanten),
- eine Markierung, die das Lesen ohne „nächste Kante“ erlaubt (etwa ein Punkt in einer Ecke jeder Fläche, abgestimmt auf die Leserichtung),
- Zahlen 1–20 auf den Flächen für die Befragung nach Paaren,
- ein passender W12 (12 Wendungen) und W10 (10 Punkte des Pentagame-Bretts).

## Lizenz

Idee und Orakel: Pentagame-Orakel, https://github.com/penta-jan/Pentagame-Orakel

---

## English summary

**Pentagame Oracle D20.** An icosahedron whose 30 edges are coloured in the five colours of the Wu Xing elements (green Wood, red Fire, yellow Earth, white Metal, blue Water). Each colour class is three pairs of opposite edges with mutually perpendicular axes. Every face shows three different edge colours, every vertex touches all five. Read the top face's three edge colours clockwise, starting with the edge nearest to you: this gives one of the 60 ordered triples of the *Pentagame Oracle*, each exactly once (20 faces × 3 starting edges). The 60 landing positions are the 60 rotations of the icosahedron, the group A₅.

Files: OpenSCAD source with parameters, body STL with edge grooves, five edge-strip STLs for multi-material printing (load as one object with six parts, do not move them), preview. For single-colour printing, print the body and paint the grooves.
