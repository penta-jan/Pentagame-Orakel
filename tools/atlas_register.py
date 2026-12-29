"""Querverweise und Register des Atlas. Wird von tools/atlas.py benutzt.

In den fertigen LaTeX-Text setzt es  1. um jeden Namen einer anderen Kulisse einen Link (\\zurkulisse{Nr}{Name}) und
2. vor jeden Registerbegriff eine Marke (\\reg{Kennung}), höchstens eine je Begriff und Absatz. Die Seitenzahlen kennt erst LaTeX:
register.tex enthält je Eintrag die Kennungen, \\regeintrag macht daraus die Seiten, sortiert und ohne Doppelte.
Darum braucht es zwischen den Läufen kein weiteres Programm, und das Register stimmt in jeder Ausgabe (mit und ohne Geschichten).
"""
import re, unicodedata

ENDUNG = {'er': '(?:er|en|em|e|es)', 'es': '(?:es|en|em|e)', 'e': '(?:e|en|er)'}
ARTIKEL = {'Der': 'der', 'Die': 'die', 'Das': 'das'}
# Kulissen, deren Name aus Eigenschaftswort und Hauptwort besteht: (Anzeige im Register, Muster)
ZWEITEILIG = {'Die Blaue Quelle': ('Blaue Quelle, die', 'Blauen? Quelle'), 'Der letzte Acker': ('Acker, der letzte', 'letzten? Ackers?'),
              'Die neue Siedlung': ('Siedlung, die neue', '[Nn]euen? Siedlung'), 'Die warme Mulde': ('Mulde, die warme', 'warmen? Mulde')}
# „Der Bauplatz wird bereits bewacht“ in Siedlerhafen ist nicht die Kulisse 45
NICHT = {(56, 45)}
# Stellen, die unberührt bleiben: Befehle mit Argumenten, einzelne Befehle, Tabellenköpfe
SCHUTZ = re.compile(r'(\\(?:akapitel|abschnitt|karte|tafeltitel|raum|begin|end|input|needspace|ort|initiale|textbf|stichwort|href|hyperlink)(?:\{[^{}]*\})+|^%.*$|^\\toprule.*$|\\begin\{xltabular\}.*$)', re.M)


def schluessel(s):
    s = unicodedata.normalize('NFKD', s.replace('ß', 'ss'))
    return re.sub(r'[^a-z0-9 ]', '', ''.join(c for c in s if not unicodedata.combining(c)).casefold())


def beugung(name):
    """Muster für einen Namen mit allen Fällen: Großer Strom, des Großen Stroms, im Großen Strom"""
    w = name.split(' ')
    if len(w) > 1 and w[0][0].isupper() and w[1][0].isupper() or len(w) == 3 and w[1][0].isupper():
        t = []
        for x in w[:-1]:
            m = re.match(r'(.*?)(er|es|e)$', x)
            t.append(re.escape(m.group(1)) + ENDUNG[m.group(2)] if m else re.escape(x))
        return ' '.join(t + [re.escape(w[-1]) + '(?:es|s|n)?'])
    if len(w) > 1: return re.escape(w[0]) + 's? ' + re.escape(' '.join(w[1:]))
    return re.escape(name) + '(?:es|s|n)?'


class Register:
    def __init__(self, G, R, begriffe):
        self.orte, self.eintraege, self.marken, self.zaehler = {}, [], {}, 0
        for n, o in G['orte'].items():
            artikel, _, rest = o['name'].partition(' ')
            if o['name'] in ZWEITEILIG: anzeige, muster = ZWEITEILIG[o['name']]
            elif artikel in ARTIKEL: anzeige, muster = '%s, %s' % (rest, ARTIKEL[artikel]), re.escape(rest) + '(?:es|s)?'
            else: anzeige, muster = o['name'], re.escape(o['name']) + 's?'
            self.orte[n] = re.compile(r'(?<![\w-])' + muster + r'(?![\w-])')
            self.eintraege.append(dict(id='o%d' % n, gruppe='Namen', anzeige=anzeige, ort=n))
        self.muster, gesehen = [], set()
        art = dict(gipfel='Berg', vulkane='Vulkan', gebirge='', fluesse='', meere='', inseln='', seen='', waelder='', steppen='')
        for k, zusatz in art.items():
            for x in G['namen'][k]:
                if not x['name'] or x['name'] in gesehen or x['name'] == 'Lagune': continue
                gesehen.add(x['name']); self.neu('Namen', x['name'] + (' (%s)' % zusatz if zusatz else ''), beugung(x['name']))
        for l in R['laender']:
            if l != 'Inseln': self.neu('Namen', l, re.escape(l) + 's?', nur={'kap'})
        for name in ('Große Schlucht', ): self.neu('Namen', name, beugung(name))
        for gruppe, l in begriffe.items():
            for anzeige, m in l.items():
                m = str(m or ''); nur = nicht = None
                for zeichen in '@!':
                    t = re.search(r'(?:^| )%s([\w,]+)$' % zeichen, m)
                    if t:
                        wert = {x if x == 'kap' else int(x) for x in t.group(1).split(',')}; m = m[:t.start()]
                        if zeichen == '@': nur = wert
                        else: nicht = wert
                self.neu(gruppe, anzeige, m or re.escape(anzeige) + (r'(?:s|n|en)?' if ' ' not in anzeige else ''), nur, nicht)

    def neu(self, gruppe, anzeige, muster, nur=None, nicht=None):
        i = 'b%d' % len(self.muster)
        self.muster.append((i, re.compile(r'(?<![\w-])(?:' + muster + ')' + r'(?!\w)' if not muster.endswith('newline') else muster), nur, nicht))
        self.eintraege.append(dict(id=i, gruppe=gruppe, anzeige=anzeige, ort=None))

    def marke(self, i):
        self.zaehler += 1; self.marken.setdefault(i, []).append('%d' % self.zaehler)
        return '\\reg{%d}' % self.zaehler

    def absatz(self, text, wo):
        """wo: Nummer der Kulisse oder 'kap'"""
        teile, einf = SCHUTZ.split(text), []
        stellen, los = [], 0
        for j, t in enumerate(teile):
            if j % 2 == 0: stellen.append((los, los + len(t)))
            los += len(t)
        frei = lambda a, b: any(x <= a and b <= y for x, y in stellen)
        belegt = []
        for n, m in self.orte.items():
            if n == wo or (wo, n) in NICHT: continue
            erste = True
            for f in m.finditer(text):
                if not frei(*f.span()): continue
                belegt.append(f.span())
                einf.append((f.start(), 1, ('' if not erste else self.marke('o%d' % n)) + '\\zurkulisse{%d}{' % n)); einf.append((f.end(), 0, '}')); erste = False
        for i, m, nur, nicht in self.muster:
            if nur and wo not in nur or nicht and wo in nicht: continue
            for f in m.finditer(text):
                if frei(f.start(), f.start() + 1) and not any(a < f.start() < b for a, b in belegt):
                    einf.append((f.start(), 0.5, self.marke(i))); break
        for pos, _, s in sorted(einf, key=lambda e: (e[0], e[1]), reverse=True): text = text[:pos] + s + text[pos:]
        return text

    def text(self, t, wo): return '\n\n'.join(self.absatz(a, wo) for a in t.split('\n\n'))

    def zeilen(self):
        """Inhalt von register.tex"""
        aus = []
        gruppen = []
        for e in self.eintraege:
            if e['gruppe'] not in gruppen: gruppen.append(e['gruppe'])
        for g in gruppen:
            aus.append('\\reggruppe{%s}' % g); letzter = None
            for e in sorted((e for e in self.eintraege if e['gruppe'] == g), key=lambda e: schluessel(e['anzeige'])):
                ids = self.marken.get(e['id'], [])
                if not ids and not e['ort']: continue
                b = schluessel(e['anzeige'])[0].upper()
                if g == 'Namen' and b != letzter: aus.append('\\regbuchstabe{%s}' % b); letzter = b
                aus.append('\\regeintrag{%s}{%s}{%s}' % (e['anzeige'], e['ort'] or '', ','.join(ids)))
        return '\n'.join(aus) + '\n'

    def ohne_treffer(self): return [e['anzeige'] for e in self.eintraege if e['id'] not in self.marken and e['gruppe'] != 'Namen']
