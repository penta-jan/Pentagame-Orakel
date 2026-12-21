# Labyrinth auf der Penrose-Parkettierung

Ein Irrgarten in Fünfeckform auf einer Penrose-Rautenparkettierung (P3), als TikZ-Grafik.
Der Weg vom Eingang (unten) zum Stern in der Mitte führt genau einmal durch jede der fünf Seiten.
In 60 kleinen Räumen stehen Zahlen; die 27 Zahlen am Lösungsweg zeigen, in der Reihenfolge des
Weges, auf Buchstaben einer Liste, die einen Spruch von Laozi ergeben (Daodejing 47):

- de: „Der Weise sieht drinnen die Welt“ (Liste in `maske-de.json`)
- en: „The wise knows the world indoors“ (Liste in `maske-en.json`)

Beide Ausgaben haben dasselbe Labyrinth, nur die Zahlen in den Räumen sind verschieden.

## Dateien

| Datei | Inhalt |
|---|---|
| `penrose_maze.py` | Erzeugt Labyrinth, Masken und TikZ-Datei (mit Selbstprüfungen) |
| `maske-de.json`, `maske-en.json` | Masken: legen das Labyrinth fest (Seed 4 usw.) und welche Zahl in welchem Raum steht |
| `labyrinth-de.tex`, `labyrinth-en.tex` | Erzeugte TikZ-Dateien (`standalone`), Seite 1 Labyrinth, Seite 2 Lösung |
| `labyrinth-de.pdf`, `labyrinth-en.pdf` | Daraus übersetzt, 110 mm breit (A5-Satzspiegel) |

Einbinden: `\includegraphics[page=1]{labyrinth/labyrinth-de.pdf}` (Labyrinth), `page=2` (Lösung).

## Neu erzeugen

Braucht Python 3 mit `numpy` und `shapely` (`pip install numpy shapely`).

```
cd labyrinth
python3 penrose_maze.py --mask maske-de.json --mode deploy --out labyrinth-de.tex
python3 penrose_maze.py --mask maske-en.json --mode deploy --out labyrinth-en.tex
pdflatex labyrinth-de.tex && pdflatex labyrinth-en.tex
```

Mit `--mask` wird genau dieses Labyrinth wieder gebaut und geprüft: derselbe Lösungsweg durch
dieselben 27 Räume, jede Zahl 1–60 genau einmal, und die Zahlen am Weg ergeben den Spruch.
Schlägt etwas fehl, bricht das Programm ab. Ein Lauf dauert etwa eine halbe Minute.

## Einstellen

- **Schrift und Größe der Zahlen:** oben in der `.tex`-Datei (`\mazenumfamily`, `\mazenumsize`;
  der Kommentar nennt die größte Größe, die überall passt) bzw. oben in `penrose_maze.py`
  (`NUMBER_FONT`, `NUMBER_SCALE`).
- **Breite der Zeichnung:** `DRAWING_WIDTH_MM = 110` oben in `penrose_maze.py`, oder einmalig `--width 140`.
- **Entwicklungsansicht:** `--mode develop` zeigt die Penrose-Rauten, färbt abgeschnittene Ecken
  blau und hinzugefügte Wände grün, mit kleinen Zahlen.
- Eine neue Maske (anderer Spruch, andere Liste): `--make-mask DATEI --letters "A,B,…" --saying "…"`.
  Alle Optionen: `python3 penrose_maze.py --help`; das Verfahren steht im Kopf von `penrose_maze.py`.
