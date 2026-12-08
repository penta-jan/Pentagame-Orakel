#!/usr/bin/env python3
"""Welche deutschen Texte haben sich seit der letzten Übersetzung geändert?

Für jeden deutschen Text (jedes Feld in den YAML-Dateien, jeder Absatz in den Kapiteln) merkt sich
daten/stand-<sprache>.yaml einen Fingerabdruck des deutschen Wortlauts, nach dem übersetzt wurde.
Weicht der heutige deutsche Text davon ab, ist die Übersetzung veraltet.

    python3 tools/uebersetzung.py                  # veraltete Übersetzungen auflisten (Englisch)
    python3 tools/uebersetzung.py abgleichen        # nach dem Übersetzen: alles als übersetzt vermerken
    python3 tools/uebersetzung.py abgleichen daten/de/tripel.yaml kapitel/de/einfuehrung.tex
                                                   # nur diese Dateien als übersetzt vermerken
    python3 tools/uebersetzung.py --streng          # Fehlercode 1, wenn etwas veraltet ist

Geprüft werden:
  daten/de/*.yaml               → daten/<sprache>/*.yaml          (je Feld)
  daten/fantasy/de/*.yaml       → daten/fantasy/<sprache>/*.yaml  (je Feld)
  kapitel/de/*.tex              → kapitel/<sprache>/*.tex          (je Absatz)
  kapitel/fantasy/de/*.tex      → kapitel/fantasy/<sprache>/*.tex  (je Absatz)
"""
import glob
import hashlib
import os
import re
import sys

import yaml

WURZEL = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
# Bauanleitungen und Altbestand, die nicht übersetzt werden
OHNE = {'daten/fantasy/de/dinge.yaml', 'daten/fantasy/de/handlungen.yaml', 'daten/fantasy/de/wendungen.yaml'}


def abdruck(text):
    return hashlib.sha1(' '.join(str(text).split()).encode('utf-8')).hexdigest()[:10]


def blaetter(obj, pfad=''):
    """Alle Texte einer YAML-Struktur mit ihrem Pfad, z. B. '17.schatten'."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from blaetter(v, '%s.%s' % (pfad, k) if pfad else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from blaetter(v, '%s[%d]' % (pfad, i))
    elif isinstance(obj, str):
        yield pfad, obj


def absaetze(text):
    return [a.strip() for a in re.split(r'\n\s*\n', text) if a.strip() and not
            all(z.lstrip().startswith('%') for z in a.strip().split('\n'))]


def quellen(sprache):
    """(deutsche Datei relativ zur Wurzel, Zieldatei, Art) für alle Paare, deren Ziel existiert."""
    paare = []
    for muster, art in (('daten/de/*.yaml', 'yaml'), ('daten/fantasy/de/*.yaml', 'yaml'),
                        ('kapitel/de/*.tex', 'tex'), ('kapitel/fantasy/de/*.tex', 'tex')):
        for p in sorted(glob.glob(os.path.join(WURZEL, muster))):
            rel = os.path.relpath(p, WURZEL)
            if rel in OHNE:
                continue
            ziel = rel.replace('/de/', '/%s/' % sprache, 1)
            paare.append((rel, ziel, art, os.path.exists(os.path.join(WURZEL, ziel))))
    return paare


def heute(rel, art):
    with open(os.path.join(WURZEL, rel), encoding='utf-8') as f:
        if art == 'yaml':
            return {k: abdruck(v) for k, v in blaetter(yaml.safe_load(f))}
        return [abdruck(a) for a in absaetze(f.read())]


def standdatei(sprache):
    return os.path.join(WURZEL, 'daten', 'stand-%s.yaml' % sprache)


def lade_stand(sprache):
    p = standdatei(sprache)
    if not os.path.exists(p):
        return None
    with open(p, encoding='utf-8') as f:
        return yaml.safe_load(f) or {}


def veraltet(sprache='en'):
    """Liste von (Datei, Beschreibung) für alles, was seit der letzten Übersetzung geändert wurde."""
    stand = lade_stand(sprache)
    if stand is None:
        return None
    out = []
    for rel, ziel, art, da in quellen(sprache):
        if not da:
            continue
        alt = stand.get(rel)
        jetzt = heute(rel, art)
        if art == 'yaml':
            alt = alt or {}
            for k, h in jetzt.items():
                if alt.get(k) != h:
                    out.append((rel, k))
        else:
            alt = set(alt or [])
            with open(os.path.join(WURZEL, rel), encoding='utf-8') as f:
                for a in absaetze(f.read()):
                    if abdruck(a) not in alt:
                        kurz = ' '.join(a.split())
                        out.append((rel, 'Absatz „%s“' % (kurz[:70] + ('…' if len(kurz) > 70 else ''))))
    return out


def abgleichen(sprache='en', nur=None):
    stand = lade_stand(sprache) or {}
    for rel, ziel, art, da in quellen(sprache):
        if da and (not nur or rel in nur):
            stand[rel] = heute(rel, art)
    with open(standdatei(sprache), 'w', encoding='utf-8') as f:
        f.write('# Fingerabdrücke der deutschen Texte, nach denen zuletzt übersetzt wurde (tools/uebersetzung.py).\n'
                '# Nicht von Hand bearbeiten; nach dem Übersetzen: python3 tools/uebersetzung.py abgleichen\n')
        yaml.safe_dump(stand, f, allow_unicode=True, sort_keys=True, width=200)
    print('daten/stand-%s.yaml: %s als übersetzt vermerkt' % (sprache, ', '.join(nur) if nur else 'alles'))


def bericht(sprache='en'):
    v = veraltet(sprache)
    if v is None:
        print('Kein Übersetzungsstand für %s; einmal: python3 tools/uebersetzung.py abgleichen' % sprache)
        return 0
    ohne = [rel for rel, ziel, art, da in quellen(sprache) if not da]
    if not v:
        print('Übersetzung %s: auf dem Stand des Deutschen' % sprache)
    else:
        print('Übersetzung %s: %d Stellen, deren Deutsch sich seit der letzten Übersetzung geändert hat:' % (sprache, len(v)))
        for rel, was in v:
            print('  %s  %s' % (rel, was))
    if ohne:
        print('ohne %s-Fassung (absichtlich?): %s' % (sprache, ', '.join(ohne)))
    return len(v)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if args and args[0] == 'abgleichen':
        abgleichen('en', args[1:] or None)
    else:
        n = bericht('en')
        sys.exit(1 if n and '--streng' in sys.argv else 0)
