# Pentagame-Orakel: alles aus den Daten erzeugen.
#   make            Buch, Karten, Schachtel, Klang-App (Deutsch)
#   make buch       nur main.pdf
#   make klang      Klang-App neu (braucht main.pdf)
#   make pruefen    vergleicht die Sprachfassungen der Daten (fehlende Übersetzungen)
# Voraussetzungen: xelatex (TeX Live), Python 3 mit pyyaml und pypdf (pip install pyyaml pypdf)

XELATEX = xelatex -interaction=nonstopmode -halt-on-error
# pentpack.sty, tex/ und build/ liegen im Hauptordner; Dateien in Unterordnern finden sie über TEXINPUTS
TEXIN   = TEXINPUTS=..:
DATEN   = $(wildcard daten/de/*.yaml)
EINTRAEGE = build/de/oberflaeche.tex

.PHONY: all buch karten schachtel klang pruefen clean

all: buch karten schachtel klang

$(EINTRAEGE): $(DATEN) tools/buch.py
	python3 tools/buch.py de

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
klang/index.html: main.pdf klang/vorlage.html tools/klang.py $(DATEN)
	python3 tools/klang.py

pruefen:
	python3 tools/pruefe.py

clean:
	rm -f *.aux *.log *.out *.toc *.ver schachtel/*.aux schachtel/*.log schachtel/*.out
