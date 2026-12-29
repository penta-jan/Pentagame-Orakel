# Pentagame-Orakel: alles aus den Daten erzeugen.
#   make            Buch, Karten, Schachtel, Klang-App (Deutsch)
#   make buch       nur main.pdf
#   make karten     Karten: cards.pdf (vorne), cards-back.pdf (QR-Codes), cards-duplex.pdf (beides, zweiseitig),
#                   cards-justieren.pdf (Justierbogen für den Versatz der Rückseiten)
#   make en         englische Fassung main-en.pdf
#   make klang      Klang-App neu (de + en)
#   make fantasy    Fantasy-Ausgabe main-fantasy.pdf
#   make fantasy-en Fantasy-Ausgabe englisch main-fantasy-en.pdf
#   make atlas      Atlas von Pentagonien main-atlas.pdf (Reiseführer und Geschichten zu den 60 Kulissen, nur Deutsch)
#   make atlas-ohne / atlas-geschichten   Atlas ohne Geschichten / nur die Geschichten (main-atlas-ohne.pdf, main-atlas-geschichten.pdf)
#   make globus     Globus aus den Daten bauen (globus/daten.json, namen.json) und für den Atlas übernehmen
#   make atlas-karten  die Karten des Atlas neu zeichnen (bilder/atlas/, braucht numpy und Pillow)
#   make geschichten / en-geschichten   Orakel mit den Geschichten nach jedem Paar und Tripel
#                   (main-geschichten.pdf, main-en-geschichten.pdf)
#   make druck / en-druck   Druckvorlage des Buchs mit Geschichten: zweiseitig, 8 mm Bindekorrektur,
#                   3 mm Beschnitt (main-geschichten-druck.pdf, main-en-geschichten-druck.pdf, 154 x 216 mm)
#   make umschlag   Umschlag des Hardcovers (umschlag.pdf), Rücken 19 mm (Fadenheftung), RUECKEN=18 für Klebebindung
#   make fantasy-druck   Fantasy-Ausgabe zum Druck: zweiseitig, 8 mm Bindekorrektur, 3 mm Beschnitt, in Graustufen
#                   (Inhalt 1/1-farbig; braucht Ghostscript) (main-fantasy-druck.pdf,
#                   main-fantasy-en-druck.pdf) und Umschläge (umschlag-fantasy-de.pdf, -en.pdf), Rücken FRUECKEN = 12 mm
#   make pruefen    vergleicht die Sprachfassungen der Daten (fehlende und veraltete Übersetzungen)
#   make abgleichen nach dem Übersetzen: heutigen deutschen Stand als übersetzt vermerken
# Voraussetzungen: xelatex (TeX Live), Python 3 mit pyyaml und pypdf (pip install pyyaml pypdf)

XELATEX = xelatex -interaction=nonstopmode -halt-on-error
# pentpack.sty, tex/ und build/ liegen im Hauptordner; Dateien in Unterordnern finden sie über TEXINPUTS
TEXIN   = TEXINPUTS=..:
DATEN   = $(wildcard daten/de/*.yaml)
EINTRAEGE = build/de/oberflaeche.tex
DATEN_EN = $(wildcard daten/en/*.yaml)
EINTRAEGE_EN = build/en/oberflaeche.tex

.PHONY: all buch en fantasy fantasy-en atlas atlas-ohne atlas-geschichten atlas-karten globus geschichten en-geschichten druck en-druck umschlag fantasy-druck karten schachtel klang pruefen abgleichen clean

all: buch en karten schachtel klang

$(EINTRAEGE): $(DATEN) tools/buch.py
	python3 tools/buch.py de

$(EINTRAEGE_EN): $(DATEN_EN) tools/buch.py
	python3 tools/buch.py en

en: main-en.pdf
main-en.pdf: main-en.tex buch.tex tex/praeambel.tex tex/schema.tex tex/haus.tex tex/rundgang.tex tex/sprache-en.tex $(wildcard kapitel/en/*.tex) pentpack.sty $(EINTRAEGE_EN)
	$(XELATEX) main-en.tex >/dev/null && python3 tools/register.py main-en en && $(XELATEX) main-en.tex >/dev/null

FANTASY = build/fantasy/de/kapitel.tex
$(FANTASY): $(DATEN) $(DATEN_EN) $(wildcard daten/fantasy/*.yaml daten/fantasy/*/*.yaml) tools/fantasy.py tools/fortsetzung.py
	python3 tools/fantasy.py

fantasy: main-fantasy.pdf
main-fantasy.pdf: main-fantasy.tex buch-fantasy.tex $(wildcard kapitel/fantasy/de/*.tex tex/*.tex build/fantasy/de/*.tex build/fantasy/de/held/*.tex) $(FANTASY)
	$(XELATEX) main-fantasy.tex >/dev/null && $(XELATEX) main-fantasy.tex >/dev/null

fantasy-en: main-fantasy-en.pdf
main-fantasy-en.pdf: main-fantasy-en.tex buch-fantasy.tex $(wildcard kapitel/fantasy/en/*.tex tex/*.tex build/fantasy/en/*.tex build/fantasy/en/held/*.tex) $(FANTASY)
	$(XELATEX) main-fantasy-en.tex >/dev/null && $(XELATEX) main-fantasy-en.tex >/dev/null

ATLAS = build/atlas/de/kulissen-westen.tex
$(ATLAS): $(DATEN) $(wildcard daten/atlas/de/*.yaml daten/atlas/de/geschichten/*.md) $(wildcard kapitel/atlas/de/*.tex) tools/atlas.py tools/atlas_register.py tools/reise.py
	python3 tools/atlas.py
atlas: main-atlas.pdf
main-atlas.pdf: main-atlas.tex buch-atlas.tex $(wildcard kapitel/atlas/de/*.tex bilder/atlas/*.jpg) $(ATLAS)
	for i in 1 2 3; do $(XELATEX) main-atlas.tex >/dev/null || exit 1; done
atlas-ohne: $(ATLAS)
	for i in 1 2 3; do $(XELATEX) -jobname=main-atlas-ohne "\\def\\ohnegeschichten{1}\\input{main-atlas}" >/dev/null || exit 1; done
atlas-geschichten: $(ATLAS)
	for i in 1 2 3; do $(XELATEX) -jobname=main-atlas-geschichten "\\def\\nurgeschichten{1}\\input{main-atlas}" >/dev/null || exit 1; done
globus:
	python3 tools/globus.py
atlas-karten:
	python3 tools/atlas_karten.py

buch: main.pdf
main.pdf: main.tex buch.tex tex/praeambel.tex tex/schema.tex tex/haus.tex tex/rundgang.tex $(wildcard kapitel/de/*.tex) pentpack.sty $(EINTRAEGE)
	$(XELATEX) main.tex >/dev/null && python3 tools/register.py main de && $(XELATEX) main.tex >/dev/null

# Vorderseiten, Rückseiten mit QR-Code zur Klang-App, beides abwechselnd für zweiseitigen Druck
karten: cards.pdf cards-back.pdf cards-duplex.pdf cards-justieren.pdf
cards.tex: $(DATEN) tools/karten.py
	python3 tools/karten.py
cards-back.tex cards-duplex.tex cards-justieren.tex: cards.tex ;
cards.pdf: cards.tex tex/praeambel.tex pentpack.sty $(EINTRAEGE)
	$(XELATEX) cards.tex >/dev/null && $(XELATEX) cards.tex >/dev/null
cards-back.pdf: cards-back.tex tex/praeambel.tex $(EINTRAEGE)
	$(XELATEX) cards-back.tex >/dev/null && $(XELATEX) cards-back.tex >/dev/null
cards-duplex.pdf: cards-duplex.tex cards.pdf cards-back.pdf
	$(XELATEX) cards-duplex.tex >/dev/null
cards-justieren.pdf: cards-justieren.tex tex/praeambel.tex $(EINTRAEGE)
	$(XELATEX) cards-justieren.tex >/dev/null && $(XELATEX) cards-justieren.tex >/dev/null

schachtel: schachtel/schachtel.pdf schachtel/schachtel-zweiseitig.pdf
schachtel/%.pdf: tools/%.koerper.tex tools/schachtel.py tex/praeambel.tex $(EINTRAEGE)
	python3 tools/schachtel.py
	cd schachtel && $(TEXIN) $(XELATEX) $*.tex >/dev/null && $(TEXIN) $(XELATEX) $*.tex >/dev/null

klang: klang/index.html
klang/index.html: klang/vorlage.html tools/klang.py $(DATEN)
	python3 tools/klang.py

geschichten: $(EINTRAEGE) $(FANTASY)
	$(XELATEX) -jobname=main-geschichten "\\def\\mitgeschichten{1}\\input{main}" >/dev/null && python3 tools/register.py main-geschichten de && $(XELATEX) -jobname=main-geschichten "\\def\\mitgeschichten{1}\\input{main}" >/dev/null

en-geschichten: $(EINTRAEGE_EN) $(FANTASY)
	$(XELATEX) -jobname=main-en-geschichten "\\def\\mitgeschichten{1}\\input{main-en}" >/dev/null && python3 tools/register.py main-en-geschichten en && $(XELATEX) -jobname=main-en-geschichten "\\def\\mitgeschichten{1}\\input{main-en}" >/dev/null

druck: $(EINTRAEGE) $(FANTASY)
	$(XELATEX) -jobname=main-geschichten-a5 "\\def\\druck{1}\\def\\mitgeschichten{1}\\input{main}" >/dev/null && python3 tools/register.py main-geschichten-a5 de && $(XELATEX) -jobname=main-geschichten-a5 "\\def\\druck{1}\\def\\mitgeschichten{1}\\input{main}" >/dev/null
	$(XELATEX) -jobname=main-geschichten-druck "\\def\\quelle{main-geschichten-a5}\\input{beschnitt}" >/dev/null

en-druck: $(EINTRAEGE_EN) $(FANTASY)
	$(XELATEX) -jobname=main-en-geschichten-a5 "\\def\\druck{1}\\def\\mitgeschichten{1}\\input{main-en}" >/dev/null && python3 tools/register.py main-en-geschichten-a5 en && $(XELATEX) -jobname=main-en-geschichten-a5 "\\def\\druck{1}\\def\\mitgeschichten{1}\\input{main-en}" >/dev/null
	$(XELATEX) -jobname=main-en-geschichten-druck "\\def\\quelle{main-en-geschichten-a5}\\input{beschnitt}" >/dev/null

# Umschlag (Hardcover, Doppelseite mit Rücken, 15 mm Beschnitt); Rücken 19 mm (Fadenheftung), RUECKEN=18 für Klebebindung
RUECKEN = 19
umschlag: umschlag.pdf
umschlag.pdf: umschlag.tex umschlag-himmel.jpg umschlag-brett.png
	$(XELATEX) "\\def\\ruecken{$(RUECKEN)}\\input{umschlag}" >/dev/null

# Fantasy-Ausgabe zum Druck (Kompakt-Buch Hardcover A5, 128 Seiten, 60 g/m² Werkdruck 2,0-fach); Rücken laut Druckerei 12 mm (Prüfung vom 15.12.2026)
FRUECKEN = 12
fantasy-druck:
	python3 tools/fantasy.py >/dev/null
	for s in "" "-en"; do \
	  $(XELATEX) -jobname=main-fantasy$$s-a5 "\\def\\druck{1}\\input{main-fantasy$$s}" >/dev/null && \
	  $(XELATEX) -jobname=main-fantasy$$s-a5 "\\def\\druck{1}\\input{main-fantasy$$s}" >/dev/null && \
	  $(XELATEX) -jobname=main-fantasy$$s-beschnitt "\\def\\quelle{main-fantasy$$s-a5}\\input{beschnitt}" >/dev/null && \
	  gs -q -dSAFER -dBATCH -dNOPAUSE -sDEVICE=pdfwrite -sColorConversionStrategy=Gray -dProcessColorModel=/DeviceGray \
	    -dCompatibilityLevel=1.6 -dAutoRotatePages=/None -dDownsampleColorImages=false -dDownsampleGrayImages=false \
	    -dAutoFilterColorImages=false -dColorImageFilter=/FlateEncode -dAutoFilterGrayImages=false -dGrayImageFilter=/FlateEncode \
	    -sOutputFile=main-fantasy$$s-druck.pdf main-fantasy$$s-beschnitt.pdf || exit 1; rm -f main-fantasy$$s-beschnitt.*; done
	for s in de en; do $(XELATEX) -jobname=umschlag-fantasy-$$s "\\def\\ruecken{$(FRUECKEN)}\\def\\sprache{$$s}\\def\\variante{karte}\\input{umschlag-fantasy}" >/dev/null || exit 1; done

pruefen:
	python3 tools/pruefe.py

# nach dem Übersetzen: den heutigen deutschen Stand als übersetzt vermerken
abgleichen:
	python3 tools/uebersetzung.py abgleichen

clean:
	rm -f *.aux *.log *.out *.toc *.ver schachtel/*.aux schachtel/*.log schachtel/*.out
