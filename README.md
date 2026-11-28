# Pentagame-Orakel – Das Buch der 60 Wandlungen

Ein Orakelbuch zu Wu Xing und dem Pentagame-Brett, dazu Karten, eine Schachtel und die Klang-App.
Die Quelle ist **`main.tex`**. Alles andere wird daraus erzeugt.

## Aufbau

| Pfad | Inhalt |
|---|---|
| `main.tex`, `pentpack.sty` | das Buch, mit dem Paket für die Brett-Schaubilder |
| `anhang.tex` | Anhang „Starke und schwache Siege“ (zurzeit nicht eingebunden) |
| `maximen_261126.txt` | Arbeitsliste der Sprüche |
| `cards.tex` / `cards.pdf` | 60 Tripel-Karten, 39 × 60 mm, 3 Bögen A4 quer mit Schnittmarken (erzeugt) |
| `schachtel/` | Faltschachtel für die Karten, einseitig und zweiseitig (erzeugt) |
| `klang/` | Klang-App: Spruch hören, Synth, Beat, Drone; installierbar als PWA |
| `erkennung/` | Prototyp: Karte per Foto erkennen (Python, OpenCV) |
| `tools/` | Erzeugerskripte für Karten, Schachtel und Klang-App |
| `work/` | Hilfsdateien (Antiprisma) |

## Bauen

    make          # Buch, Karten, Schachtel, Klang-App
    make buch     # nur main.pdf
    make klang    # Klang-App aus main.tex + main.pdf neu erzeugen

Voraussetzungen: XeLaTeX (TeX Live) mit Noto Serif CJK TC; Python 3 mit `pypdf`.

**Nach einer Änderung an Sprüchen, Titeln oder Seiten** `make` ausführen.
Karten und Klang-App übernehmen die Änderungen dann von selbst.
Für die installierte App in `klang/sw.js` die `VERSION` hochzählen (`klang-v2` …), damit Handys die neue Fassung laden.

Druckfassung des Buchs, zweiseitig: `xelatex "\def\druck{1}\input{main}"`.

## Klang-App

- Lokal: `klang/index.html` im Browser öffnen. Sie läuft offline, der Buch-Link öffnet `klang/pentagame-orakel.pdf`.
- Als App: Der Workflow `.github/workflows/klang-pages.yml` veröffentlicht `klang/` bei jedem Push über GitHub Pages.
  Einmalig unter *Settings → Pages → Source* „GitHub Actions“ wählen.
  Danach die Pages-Adresse auf dem Handy öffnen und „Zum Startbildschirm“ wählen. Die App läuft dann auch offline.
- Die Gestaltung der App steht in `klang/vorlage.html`. `index.html` nicht von Hand ändern, es wird überschrieben.

## Karten und Schachtel drucken

In tatsächlicher Größe drucken (100 %, nicht „an Seite anpassen“), zum Beispiel:

    lp -d <Drucker> -o media=A4 -o fit-to-page=false cards.pdf

Schachtel zweiseitig: Seite 1 drucken, Blatt wenden, dann Seite 2 (Wenden um die lange Kante) oder Seite 3 (um die kurze Kante).
Den Versatz beim Wenden gleicht `\def\versatz{…}` (mm) in `tools/schachtel-zweiseitig.koerper.tex` aus.

## Kartenerkennung (Prototyp)

    pip install opencv-python numpy
    python3 erkennung/erkenne3.py erkennung/testfotos/*.png

Die Erkennung prüft drei unabhängige Belege und nimmt die Karte ab zwei übereinstimmenden an:
- welche Elemente im Schaubild farbig sind (das Dreieck),
- die Reihenfolge der drei Elementkreise,
- das Pfeilmuster (Vergleich mit `templates.npz`, gewonnen aus `cards.pdf`).
