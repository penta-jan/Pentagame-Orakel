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

- `pentagame-w20.3mf`: **zum Drucken.** Ein Objekt aus sechs Teilen (Körper und fünf Farbleisten), schon richtig zueinander und auf eine Fläche gestellt.
- `pentagame-w20.scad`: OpenSCAD-Quelle mit allen Maßen als Parameter
- `w20-koerper.stl`: der Würfelkörper mit Rillen an den Kanten (allein druckbar, zum Bemalen)
- `w20-farbe0.stl` … `w20-farbe4.stl`: die Kantenleisten je Farbe (0 Holz, 1 Feuer, 2 Erde, 3 Metall, 4 Wasser). **Nicht einzeln druckbar:** Jede Datei besteht aus sechs dünnen Leisten an verschiedenen Kanten, die nur zusammen mit dem Körper Halt haben.
- `vorschau.png`: Ansicht von zwei Seiten

Standardmaße: Kantenlänge 14 mm (etwa 21 mm von Fläche zu Fläche, wie ein üblicher W20), Leistenbreite 1,2 mm auf jeder Fläche, Leisten enden 2,6 mm vor den Ecken, Ecken leicht gerundet. Der Würfel steht auf einer Fläche, die Unterseite liegt bei z = 0.

## Drucken

**Mehrfarbig (AMS, MMU, Werkzeugwechsler):** `pentagame-w20.3mf` öffnen (Bambu Studio, OrcaSlicer, PrusaSlicer). Es erscheint als **ein** Objekt mit sechs Teilen; jedem Teil das passende Filament zuweisen: Körper grau oder schwarz, Leisten grün, rot, gelb, weiß, blau. Teile nicht einzeln verschieben oder auf das Bett fallen lassen. Wer lieber die STL-Dateien nimmt, lädt alle sechs **gleichzeitig** und bestätigt die Frage des Slicers, ob sie ein Objekt aus mehreren Teilen sind; einzeln geladen fallen die Leisten auf das Bett und schweben im Druck.

Zusammen bilden die sechs Teile einen vollständigen Ikosaeder; keine Schicht hat lose Teile. Überhänge: Nur die drei Flächen neben der Standfläche hängen über (etwa 48° gegen die Senkrechte); das gelingt meist ohne Stützen, sonst Baumstützen nur vom Druckbett. Alles aus demselben Material drucken, mit 100 % Füllung, damit der Würfel ausgewogen bleibt.

**Einfarbig und bemalt:** Nur `w20-koerper.stl` drucken. Die Rillen an den Kanten mit Acrylfarbe oder Lackstift ausmalen. Welche Kante welche Farbe bekommt, zeigt die farbige Vorschau in OpenSCAD (`teil = "vorschau"`) oder `vorschau.png`.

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

**To print:** open `pentagame-w20.3mf` – one object made of six parts (body plus five colour strips), already standing on a face – and assign a filament to each part. The colour-strip STLs are not printable on their own: each consists of six thin strips on different edges that are held only by the body; if you use the STLs, load all six at once as one multi-part object. Only the three faces next to the base overhang (about 48° from vertical); supports are usually unnecessary. Print everything in the same material at 100 % infill. For single-colour printing, print the body STL and paint the grooves.
