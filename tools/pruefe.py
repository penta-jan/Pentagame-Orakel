"""Vergleicht die Sprachfassungen in daten/: fehlende oder überzählige Einträge und Felder,
leere Texte, unausgeglichene Klammern, Platzhalter (#1, #2) in den Oberflächentexten.

    python3 tools/pruefe.py            # alle Sprachen gegen Deutsch
    python3 tools/pruefe.py en         # nur Englisch

Deutsch (daten/de) ist die Vorlage; jede andere Sprache soll dieselben Schlüssel haben.
"""
import os, re, sys
import yaml

WURZEL = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DATEN = os.path.join(WURZEL, 'daten')
DATEIEN = ['oberflaeche', 'elemente', 'richtungen', 'paare', 'wendungen', 'tripel']
# Felder, die Struktur sind und in jeder Sprache gleich bleiben müssen
GLEICH = {'tripel': ['elemente', 'wendung'], 'elemente': ['zeichen', 'pinyin'], 'richtungen': ['zeichen', 'pinyin']}


def lade(sprache, name):
    p = os.path.join(DATEN, sprache, name + '.yaml')
    if not os.path.exists(p):
        return None
    with open(p, encoding='utf-8') as f:
        return yaml.safe_load(f)


def klammern_ok(s):
    tiefe = 0
    i = 0
    while i < len(s):
        if s[i] == '\\':
            i += 2; continue
        tiefe += {'{': 1, '}': -1}.get(s[i], 0)
        if tiefe < 0:
            return False
        i += 1
    return tiefe == 0


def vergleiche(vorlage, andere, pfad, fehler):
    if isinstance(vorlage, dict) and pfad.endswith('.tabelle'):
        # Tabellenzeilen: Beschriftungen werden übersetzt, nur die Zahl der Zeilen zählt
        if not isinstance(andere, dict) or len(andere) != len(vorlage):
            fehler.append('%s: %d Zeilen erwartet' % (pfad, len(vorlage)))
        return
    if isinstance(vorlage, dict):
        if not isinstance(andere, dict):
            fehler.append('%s: sollte eine Zuordnung sein' % pfad); return
        for k in vorlage:
            if k not in andere:
                fehler.append('%s.%s: fehlt' % (pfad, k))
            else:
                vergleiche(vorlage[k], andere[k], '%s.%s' % (pfad, k), fehler)
        for k in andere:
            if k not in vorlage:
                fehler.append('%s.%s: nicht in der deutschen Fassung' % (pfad, k))
    elif isinstance(vorlage, list):
        if not isinstance(andere, list) or len(andere) != len(vorlage):
            fehler.append('%s: Liste mit %d Einträgen erwartet' % (pfad, len(vorlage)))
    elif isinstance(vorlage, str):
        if not isinstance(andere, str) or not andere.strip():
            fehler.append('%s: leer' % pfad)
        elif not klammern_ok(andere):
            fehler.append('%s: geschweifte Klammern nicht ausgeglichen' % pfad)
        elif set(re.findall(r'#\d', vorlage)) != set(re.findall(r'#\d', andere)):
            fehler.append('%s: Platzhalter %s erwartet' % (pfad, ' '.join(sorted(set(re.findall(r'#\d', vorlage))))))


def pruefe(sprache):
    fehler = []
    for name in DATEIEN:
        v, a = lade('de', name), lade(sprache, name)
        if a is None:
            fehler.append('%s.yaml fehlt' % name); continue
        vergleiche(v, a, name, fehler)
        for feld in GLEICH.get(name, []):
            for k in v:
                if k in a and v[k].get(feld) != a[k].get(feld):
                    fehler.append('%s.%s.%s: muss gleich bleiben (%s)' % (name, k, feld, v[k].get(feld)))
    return fehler


if __name__ == '__main__':
    sprachen = sys.argv[1:] or sorted(d for d in os.listdir(DATEN) if d not in ('de', 'fantasy'))
    gesamt = 0
    # Deutsch selbst: nur Klammern prüfen
    for name in DATEIEN:
        f = []
        vergleiche(lade('de', name), lade('de', name), name, f)
        for x in f:
            print('de:', x)
        gesamt += len(f)
    for s in sprachen:
        f = pruefe(s)
        print('%s: %s' % (s, 'vollständig' if not f else '%d Hinweise' % len(f)))
        for x in f[:200]:
            print('  ', x)
        gesamt += len(f)
    sys.exit(1 if gesamt else 0)
