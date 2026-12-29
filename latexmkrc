# Overleaf und latexmk: vor dem Übersetzen die Einträge aus den YAML-Daten erzeugen.
# Schlägt das fehl (etwa ohne Python oder pyyaml), bleiben die Dateien in build/ aus dem Repository gültig.
system("python3 tools/buch.py de >/dev/null 2>&1; python3 tools/buch.py en >/dev/null 2>&1; python3 tools/fantasy.py >/dev/null 2>&1; python3 tools/atlas.py >/dev/null 2>&1");
