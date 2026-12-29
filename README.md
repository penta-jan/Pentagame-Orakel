# Pentagame-Orakel – Das Buch der 60 Weisheiten

Ein Orakelbuch zu Wu Xing und dem Pentagame-Brett, dazu Karten, eine Schachtel und die Klang-App.
Die Texte stehen in **`daten/`** (Einträge, YAML) und **`kapitel/`** (Fließtext). Buch, Karten und App werden daraus erzeugt.

## Aufbau

Das Buch besteht aus drei Teilen: Gerüst, Daten und Fließtext.

| Pfad | Inhalt |
|---|---|
| `main.tex`, `main-en.tex` | deutsche und englische Fassung: wählen die Sprache und binden `buch.tex` ein |
| `buch.tex` | Gerüst: Reihenfolge der Kapitel, für alle Sprachen gleich |
| `tex/praeambel.tex`, `pentpack.sty` | Makros, Layout, Schaubilder (sprachneutral) |
| `tex/sprache-de.tex` | Silbentrennung und Babel-Einstellung der Sprache |
| `daten/de/*.yaml` | **die Einträge**: Elemente, Richtungen, Paare, Wendungen, Tripel und die Texte der Oberfläche |
| `kapitel/de/*.tex` | **der Fließtext**: Einführung, Kapitel-Einleitungen, Nachwort, Quellen |
| `build/de/*.tex` | aus den YAML-Daten erzeugt (`tools/buch.py`), nicht von Hand ändern; liegt im Repository, damit Overleaf kompiliert |
| `main-atlas.tex`, `buch-atlas.tex` | **Atlas von Pentagonien** (in Arbeit, nur Deutsch): Reiseführer und Ursprungssagen zu den 60 Kulissen; `make atlas`. Vierzehn längere Geschichten lassen sich in `main-atlas.tex` dazuschalten (`\mitgeschichten`) |
| `kapitel/atlas/de/*.tex` | Atlas, Fließtext: der Mond und die Einleitungen zu den vier Großräumen |
| `daten/atlas/de/` | Atlas, Daten (**hier liegt die maßgebliche Fassung** aller Reiseführertexte und Geschichten, seit 29.12.2026): `raeume.yaml` (Aufbau, Reihenfolge, Länder, Karten), `reisefuehrer.yaml` (Texte mit Platzhaltern), `sagen.yaml` (Ursprungssagen), `register.yaml` (Sachregister), `geschichten/<Nr>.md`, `wege.yaml`, `handel.yaml`, `markt.yaml`, `wasser.yaml`; `grundlage/` (Lage, Linien, Steckbriefe, Namen); `globus.yaml` wird mit `make globus` erzeugt, nicht von Hand ändern |
| `globus/` | **Globus von Pentagonien**: Programm, Texturen, Geländemodell und Arbeitsskripte, siehe `globus/README.md`; `make globus` (`tools/globus.py`) |
| `build/atlas/de/*.tex`, `bilder/atlas/` | Atlas, erzeugt: je Kulisse `ort/<Nr>.tex` und `geschichte/<Nr>.tex`, dazu Tafeln (`tools/atlas.py`, rechnet mit `tools/reise.py`), Karten (`tools/atlas_karten.py`) |
| `anhang.tex` | Anhang „Starke und schwache Siege“ (zurzeit nicht eingebunden) |
| `maximen_261126.txt` | Arbeitsliste der Sprüche |
| `cards.tex` / `cards.pdf` | 60 Tripel-Karten, 39 × 60 mm, 3 Bögen A4 quer mit Schnittmarken (erzeugt) |
| `cards-back.tex` / `cards-back.pdf` | Rückseiten der Karten: je ein QR-Code, der die Klang-App mit dem Tripel der Vorderseite öffnet (erzeugt) |
| `cards-duplex.tex` / `cards-duplex.pdf` | Vorder- und Rückseiten abwechselnd, für zweiseitigen Druck (erzeugt) |
| `cards-justieren.tex` / `cards-justieren.pdf` | Justierbogen: misst, wie weit der Drucker die Rückseiten verschiebt (erzeugt) |
| `schachtel/` | Faltschachtel für die Karten, einseitig und zweiseitig (erzeugt) |
| `klang/` | Klang-App: Spruch hören, Synth, Beat, Drone; installierbar als PWA |
| `erkennung/` | Prototyp: Karte per Foto erkennen (Python, OpenCV) |
| `tools/` | Erzeuger: `buch.py` (Einträge), `karten.py`, `schachtel.py`, `klang.py`, `pruefe.py`, `nachbarn.py` (Haus der Tripel: prüft und schreibt `tex/rundgang.tex`) |
| `work/` | Hilfsdateien (Antiprisma) |

### Die Daten

Jede YAML-Datei beschreibt eine Art von Eintrag. Die Schlüssel sind interne Namen und bleiben in jeder Sprache gleich:
Holz … Wasser, Richtungen 1–4, Wendungen I–XII, Tripel 1–60, Paare „Holz-Feuer“.

- `tripel.yaml`: `elemente` und `wendung` bestimmen das Schaubild; `titel`, `bild`, `sinn`, `urteil`, `licht`, `schatten` sind Text.
- `paare.yaml`, `wendungen.yaml`: Name bzw. Titel, Sinn, Urteil, Licht, Schatten.
- `elemente.yaml`, `richtungen.yaml`: dazu Zeichen, Pinyin, Tabelle und Erläuterung.
- `oberflaeche.yaml`: Beschriftungen in den Makros („Im Licht:“, „Alle sechs Tripel:“ …). `#1`, `#2` sind Platzhalter.

Texte dürfen LaTeX enthalten (`\textit{…}`, `{\cjk 木}`, `~`).
Was sich aus der Struktur ergibt, berechnet `tools/buch.py` und steht nicht in den Daten:
Nummern, Reihenfolge, die Tripel-Listen bei Paaren und Wendungen, Yin- oder Yang-Dreieck.

## Bauen

    make          # Einträge erzeugen, dann Buch, Karten, Schachtel, Klang-App
    make buch     # nur main.pdf
    make klang    # Klang-App neu (braucht main.pdf)
    make pruefen  # Sprachfassungen vergleichen

Voraussetzungen: XeLaTeX (TeX Live) mit Noto Serif CJK TC; Python 3 mit `pyyaml` und `pypdf`.

Ohne `make`: erst `python3 tools/buch.py de`, dann `xelatex main.tex` (zweimal).

**Overleaf:** `main.tex` kompiliert dort wie bisher, denn die erzeugten Dateien in `build/` liegen im Repository.
Nach jedem Push, der `daten/` ändert, erzeugt die GitHub-Action „Einträge erzeugen“ sie neu und legt sie ab.
Danach in Overleaf einmal von GitHub holen. Zusätzlich versucht `latexmkrc`, sie direkt beim Kompilieren zu erzeugen;
klappt das auf Overleaf, wirken Änderungen an den YAML-Dateien sofort.

**Nach einer Änderung an Sprüchen, Titeln oder Seiten** `make` ausführen.
Karten und Klang-App übernehmen die Änderungen dann von selbst.
Für die installierte App in `klang/sw.js` die `VERSION` hochzählen (`klang-v2` …), damit Handys die neue Fassung laden.

Druckfassung des Buchs, zweiseitig: `xelatex "\def\druck{1}\input{main}"`.

## Übersetzen

Die englische Fassung ist angelegt: `daten/en/`, `kapitel/en/`, `tex/sprache-en.tex`, `main-en.tex` (`make en`).
Sie ist ein Entwurf und braucht die Durchsicht eines Muttersprachlers. Schreibweise britisch.

So entsteht eine weitere Sprache:

1. `daten/de` nach `daten/en` kopieren und die Texte übersetzen. Die Schlüssel bleiben stehen, ebenso `elemente`, `wendung`, `zeichen` und `pinyin`.
2. `kapitel/de` nach `kapitel/en` kopieren und den Fließtext übersetzen.
3. `tex/sprache-en.tex` mit `\usepackage[english]{babel}` anlegen.
4. `main-en.tex` wie `main.tex` anlegen, mit `\newcommand{\sprache}{en}`.
5. `python3 tools/pruefe.py en` meldet fehlende Einträge, leere Felder, kaputte Klammern und vergessene Platzhalter.
6. `python3 tools/buch.py en && xelatex main-en.tex`.

## Klang-App

- Lokal: `klang/index.html` im Browser öffnen. Sie läuft offline, auf Deutsch und Englisch (Schalter oben rechts).
- `make klang` (oder `python3 tools/klang.py`) baut sie aus `daten/de` und `daten/en` neu.
- Als App: Der Workflow `.github/workflows/klang-pages.yml` veröffentlicht `klang/` bei jedem Push über GitHub Pages.
  Einmalig unter *Settings → Pages → Source* „GitHub Actions“ wählen.
  Danach die Pages-Adresse auf dem Handy öffnen und „Zum Startbildschirm“ wählen. Die App läuft dann auch offline.
- Adresse: https://orakel.pentagame.org/ (eigene Domain für GitHub Pages: bei Strato ein CNAME-Eintrag `orakel.pentagame.org` → `penta-jan.github.io`, in GitHub unter *Settings → Pages → Custom domain*).
  Alte Links auf `penta-jan.github.io/Pentagame-Orakel/…` leiten dorthin weiter.
- Vorschau beim Teilen in sozialen Netzwerken: Open-Graph- und Twitter-Angaben im Kopf von `klang/vorlage.html` und `klang/advent.html`, Bild `klang/vorschau.png` (1200 × 630, neu erzeugen mit `node tools/vorschaubild.js`).
- Die Gestaltung der App steht in `klang/vorlage.html`. `index.html` nicht von Hand ändern, es wird überschrieben.
- Adventskalender: Teil der App unter `index.html#advent` (`klang/advent.html` leitet dorthin weiter). 24 Türen, hinter jeder ein Tripel; welche Tripel, ergibt sich zufällig aus dem Jahr, für alle gleich. Ein Tippen auf die drei Kreise wählt das Tripel und spielt es ab. Zum Ausprobieren eines Tages: `index.html?tag=5#advent`. Vom 1. Dezember bis 6. Januar steht unter jedem Spruch ein Knopf „Adventskalender“ neben „Spenden über PayPal“. Vom 1. bis 24. Dezember startet die App im Kalender, wenn sie ohne eigene Adresse geöffnet wird (geteilte Links und QR-Codes öffnen weiter ihr Tripel).

## Karten und Schachtel drucken

In tatsächlicher Größe drucken (100 %, nicht „an Seite anpassen“), zum Beispiel:

    lp -d <Drucker> -o media=A4 -o fit-to-page=false cards.pdf

Karten mit Rückseite: `cards-duplex.pdf` zweiseitig drucken, **Wenden um die kurze Kante**, 100 %:

    lp -d <Drucker> -o media=A4 -o fit-to-page=false -o sides=two-sided-short-edge cards-duplex.pdf

Jede Rückseite trägt einen QR-Code auf `https://orakel.pentagame.org/#<element>-<element>-<element>`; er öffnet die Klang-App mit dem Tripel der Vorderseite.
Die Rückseiten sind gespiegelt angeordnet und verraten das Tripel nicht, die Karten lassen sich also verdeckt ziehen.
Ohne Duplexdrucker: `cards.pdf` drucken, Blätter um die kurze Kante wenden und wieder einlegen, dann `cards-back.pdf`.
Verschieben sich Vorder- und Rückseite gegeneinander (viele Drucker lassen an den Rändern einige Millimeter frei und versetzen oder verkleinern dabei die Seite):

1. `cards-justieren.pdf` genauso zweiseitig drucken (kurze Kante, 100 %).
2. Das Blatt gegen das Licht halten, Rückseite zu dir. Wo die senkrechte Linie der Vorderseite die waagrechte Skala kreuzt, steht der Wert für `VERSATZ_X`; wo die waagrechte Linie die senkrechte Skala kreuzt, der für `VERSATZ_Y` (mm, die mittlere Skala zählt).
3. Beide Werte in `tools/karten.py` eintragen (`VERSATZ_X, VERSATZ_Y = …`), `make karten`, dann `cards-duplex.pdf` drucken.

Der Versatz hängt vom Drucker ab; für einen anderen Drucker neu messen.

Schachtel zweiseitig: Seite 1 drucken, Blatt wenden, dann Seite 2 (Wenden um die lange Kante) oder Seite 3 (um die kurze Kante).
Den Versatz beim Wenden gleicht `\def\versatz{…}` (mm) in `tools/schachtel-zweiseitig.koerper.tex` aus.

## Kartenerkennung (Prototyp)

    pip install opencv-python numpy
    python3 erkennung/erkenne3.py erkennung/testfotos/*.png

Die Erkennung prüft drei unabhängige Belege und nimmt die Karte ab zwei übereinstimmenden an:
- welche Elemente im Schaubild farbig sind (das Dreieck),
- die Reihenfolge der drei Elementkreise,
- das Pfeilmuster (Vergleich mit `templates.npz`, gewonnen aus `cards.pdf`).

## Rechte

© 2026 Jan Suchanek. Alle Rechte vorbehalten, siehe `LICENSE`.
