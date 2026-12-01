# Pentagame-Orakel: alles aus den Daten erzeugen.
#   make            Buch, Karten, Schachtel, Klang-App (Deutsch)
#   make buch       nur main.pdf
#   make en         englische Fassung main-en.pdf
#   make klang      Klang-App neu (de + en)
#   make pruefen    vergleicht die Sprachfassungen der Daten (fehlende Übersetzungen)
# Voraussetzungen: xelatex (TeX Live), Python 3 mit pyyaml und pypdf (pip install pyyaml pypdf)

XELATEX = xelatex -interaction=nonstopmode -halt-on-error
# pentpack.sty, tex/ und build/ liegen im Hauptordner; Dateien in Unterordnern finden sie über TEXINPUTS
TEXIN   = TEXINPUTS=..:
DATEN   = $(wildcard daten/de/*.yaml)
EINTRAEGE = build/de/oberflaeche.tex
DATEN_EN = $(wildcard daten/en/*.yaml)
EINTRAEGE_EN = build/en/oberflaeche.tex

.PHONY: all buch en karten schachtel klang pruefen clean

all: buch en karten schachtel klang

$(EINTRAEGE): $(DATEN) tools/buch.py
	python3 tools/buch.py de

$(EINTRAEGE_EN): $(DATEN_EN) tools/buch.py
	python3 tools/buch.py en

en: main-en.pdf
main-en.pdf: main-en.tex buch.tex tex/praeambel.tex tex/sprache-en.tex $(wildcard kapitel/en/*.tex) pentpack.sty $(EINTRAEGE_EN)
	$(XELATEX) main-en.tex >/dev/null && $(XELATEX) main-en.tex >/dev/null

buch: main.pdf
main.pdf: main.tex buch.tex tex/praeambel.tex $(wildcard kapitel/de/*.tex) pentpack.sty $(EINTRAEGE)
	$(XELATEX) main.tex >/dev/null && $(XELATEX) main.tex >/dev/null

karten: cards.pdf
cards.pdf: $(DATEN) tools/karten.py tex/praeambel.tex $(EINTRAEGE)
	python3 tools/karten.py
	$(XELATEX) cards.tex >/dev/null && $(XELATEX) cards.tex >/dev/null

schachtel: schachtel/schachtel.pdf schachtel/schachtel-zweiseitig.pdf
schachtel/%.pdf: tools/%.koerper.tex tools/schachtel.py tex/praeambel.tex $(EINTRAEGE)
	python3 tools/schachtel.py
	cd schachtel && $(TEXIN) $(XELATEX) $*.tex >/dev/null && $(TEXIN) $(XELATEX) $*.tex >/dev/null

klang: klang/index.html
klang/index.html: klang/vorlage.html klang/advent-vorlage.html tools/klang.py $(DATEN)
	python3 tools/klang.py

pruefen:
	python3 tools/pruefe.py

clean:
	rm -f *.aux *.log *.out *.toc *.ver schachtel/*.aux schachtel/*.log schachtel/*.out
