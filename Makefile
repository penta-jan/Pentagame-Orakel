# Pentagame-Orakel: alles aus main.tex erzeugen.
#   make          Buch, Karten, Schachtel, Klang-App
#   make buch     nur das Buch (main.pdf)
#   make klang    Klang-App neu (braucht main.pdf)
# Voraussetzungen: xelatex (TeX Live), Python 3 mit pypdf (pip install pypdf)

XELATEX = xelatex -interaction=nonstopmode -halt-on-error
# pentpack.sty liegt im Hauptordner; Dateien in Unterordnern finden es über TEXINPUTS
TEXIN   = TEXINPUTS=..:

.PHONY: all buch karten schachtel klang clean

all: buch karten schachtel klang

buch: main.pdf
main.pdf: main.tex anhang.tex pentpack.sty
	$(XELATEX) main.tex >/dev/null && $(XELATEX) main.tex >/dev/null

karten: cards.pdf
cards.pdf: main.tex tools/karten.py
	python3 tools/karten.py
	$(XELATEX) cards.tex >/dev/null && $(XELATEX) cards.tex >/dev/null

schachtel: schachtel/schachtel.pdf schachtel/schachtel-zweiseitig.pdf
schachtel/%.pdf: tools/%.koerper.tex tools/schachtel.py main.tex
	python3 tools/schachtel.py
	cd schachtel && $(TEXIN) $(XELATEX) $*.tex >/dev/null && $(TEXIN) $(XELATEX) $*.tex >/dev/null

klang: klang/index.html
klang/index.html: main.pdf klang/vorlage.html tools/klang.py
	python3 tools/klang.py

clean:
	rm -f *.aux *.log *.out *.toc schachtel/*.aux schachtel/*.log schachtel/*.out
