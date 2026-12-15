#!/usr/bin/env python3
"""Fantasy-Ausgabe: erzeugt aus Figuren, Dingen und Handlungen (daten/fantasy/de)
und den Sprüchen des Orakels (daten/de) die Begegnungen (Paare) als Entwurf.

Aufruf: python3 tools/fantasy.py   → build/fantasy/de/begegnungen.md, kapitel.md (Entwurf zum Lesen)
                                   und begegnungen.tex, kapitel.tex, verzeichnis.tex (für main-fantasy.tex)
"""
import hashlib
import os
import re
import yaml

EL = ['Holz', 'Feuer', 'Erde', 'Metall', 'Wasser']
SCHRITTE = [1, 4, 2, 3]                      # Reihenfolge im Buch: +1, −1, +2, −2
BUCHSTABEN = 'ABCDEFGHIKLMNOPQRSTU'          # wie im Orakel-Buch, ohne J
ENDUNG_AKK = {'m': 'en', 'f': 'e', 'n': ''}  # seinen / seine / sein
UNBEST_AKK = {'m': 'einen', 'f': 'eine', 'n': 'ein'}
POSS_NOM = {'m': '', 'f': 'e', 'n': ''}  # sein / seine / sein
BEST_AKK = {'m': 'den', 'f': 'die', 'n': 'das'}


def lade(pfad):
    with open(pfad, encoding='utf-8') as f:
        return yaml.safe_load(f)


def ziel(a, s):
    return EL[(EL.index(a) + s) % 5]


def wahl(liste, *schluessel):
    """Stabile, aber gestreute Auswahl: dieselbe Begegnung bekommt immer dasselbe."""
    h = int(hashlib.md5('|'.join(map(str, schluessel)).encode()).hexdigest(), 16)
    return liste[h % len(liste)]


def gross(s):
    return s[0].upper() + s[1:]


def ding_mit_possessiv(figur, ding):
    if ding.get('abstrakt'):
        return '%s %s' % (UNBEST_AKK[ding['g']], ding['wort'])
    return '%s%s %s' % (figur['poss'], ENDUNG_AKK[ding['g']], ding['wort'])


def ding_von(figur, ding):
    """Ding eines anderen, eindeutig: 'das Schwert des Ritters' bzw. 'einen Rat von der Müllerin'."""
    if ding.get('abstrakt'):
        return '%s %s %s' % (UNBEST_AKK[ding['g']], ding['wort'], von(figur))
    return '%s %s %s' % (BEST_AKK[ding['g']], ding['wort'], figur['gen'])


def von(figur):
    d = figur['dat']
    return 'vom ' + d[4:] if d.startswith('dem ') else 'von ' + d


def handlung(a, b, s, F, D, H):
    A, B = F[a], F[b]
    h = H[s]
    besitzer = a if h['wessen'] == 'A' else b
    pool = D[besitzer]['eigen'] + D[besitzer]['geteilt']
    ding = wahl(pool, a, b, s, 'ding')
    vorlage = wahl(h['vorlagen_abstrakt'] if ding.get('abstrakt') else h['vorlagen'], a, b, s, 'vorlage')
    satz = vorlage.format(
        A=gross(A['nom']), B_dat=B['dat'], B_akk=B['akk'], B_nom=B['pron']['nom'],
        ding_A_nom='%s%s %s' % (A['poss'], POSS_NOM[ding['g']], ding['wort']),
        vor_B='vor ' + B['dat'],
        ding_A=ding_mit_possessiv(A, ding), ding_B=ding_von(B, ding), ding_B_kurz=ding_mit_possessiv(B, ding))
    return satz, ding


def saetze(text):
    return re.split(r'(?<=[.!?:;])\s+(?=[A-ZÄÖÜ»])', text.strip())


def fuelle(vorlage, p, pa=None, pb=None):
    """Ersetzt {L1}, {L2-3}, {L}, {S}, {S1} … durch Sätze aus Licht und Schatten;
    {AL…}/{AS…} und {BL…}/{BS…} holen sie aus dem ersten bzw. zweiten Paar eines Tripels."""
    quellen = {'L': saetze(p['licht']), 'S': saetze(p['schatten'])}
    for vor, q in (('A', pa), ('B', pb)):
        if q:
            quellen[vor + 'L'] = saetze(q['licht']); quellen[vor + 'S'] = saetze(q['schatten'])

    def ersatz(m):
        q, von, bis = m.group(1), m.group(2), m.group(3)
        if not von:
            return ' '.join(quellen[q])
        a = int(von); b = int(bis) if bis else a
        return ' '.join(quellen[q][a - 1:b])
    text = re.sub(r'\{((?:[AB])?[LS])(?:(\d+)(?:-(\d+))?)?\}', ersatz, vorlage)
    # Vor dem Begleitsatz fällt der Punkt in der Rede weg: »Komm«, sagte sie.
    return re.sub(r'\.«,', '«,', text)


def mit_namen(text, X):
    """In Geschichten und Begegnungen, die X beginnt, heißt X beim Vornamen statt beim Titel.
    „der Ritter“ → „Rüdiger“, „das Pferd des Ritters“ → „Rüdigers Pferd“, „zur Mühle der Müllerin“ →
    „zu Morganas Mühle“, „zur Bäuerin“ → „zu Berta“."""
    n, t = X['vorname'], X['name']
    gen = n + ('' if n.endswith('s') else 's')
    g = ('des %ss?' % t) if X['geschlecht'] == 'm' else ('der %s' % t)
    zus = {'zur': 'zu', 'zum': 'zu', 'vom': 'von', 'beim': 'bei', 'im': 'in', 'am': 'an', 'ins': 'in', 'ans': 'an'}
    stopp = {'sich', 'über', 'unter', 'oder', 'aber', 'die', 'der', 'das', 'den', 'dem', 'des', 'wieder', 'immer',
             'sie', 'ihr', 'ihm', 'ihn', 'nur', 'noch', 'schon', 'auch', 'nicht', 'mit', 'auf', 'in', 'an', 'zu'}
    def gen_ersetzen(m):
        if any(w in stopp for w in m.group(2).split()):
            return m.group(0)
        vor = m.group(1)
        vor = (zus[vor.lower()] if vor.lower() in zus else '')
        if vor and m.group(1)[0].isupper():
            vor = vor.capitalize()
        return '%s%s %s%s' % (vor + ' ' if vor else '', gen, m.group(2), m.group(3))
    # Zwischenwörter dürfen keine Stoppwörter sein; sonst setzt die Suche beim nächsten Artikel neu an
    # („auf der die Kühe der Bäuerin“ → „auf der Bertas Kühe“, nicht „die Kühe Berta“).
    zw = r'(?:(?!(?:%s)\s)[a-zäöüß]+\s+)' % '|'.join(sorted(stopp))
    text = re.sub(r'\b(der|die|das|den|dem|des|Der|Die|Das|Den|Dem|Des|zur|zum|vom|beim|im|am|ins|ans|Zur|Zum|Vom|Beim|Im|Am)\s+(' + zw + r'*?)([A-ZÄÖÜ][\wäöüß]*)\s+' + g + r'\b',
                  gen_ersetzen, text)
    text = re.sub(r'\b' + g + r'\b', 'von ' + n, text) if X['geschlecht'] == 'm' else text
    for a, b in (('vom ' + t, 'von ' + n), ('zum ' + t, 'zu ' + n), ('beim ' + t, 'bei ' + n),
                 ('zur ' + t, 'zu ' + n), ('von der ' + t, 'von ' + n)):
        text = re.sub(r'\b%s\b' % a, b, text)
    text = re.sub(r'\b[Dd](?:er|ie|en|em) %s\b' % t, n, text)
    return text


def begegnung(a, b, s, F, D, H, P, Z=None):
    p = P['%s-%s' % (a, b)]
    if Z and '%s-%s' % (a, b) in Z:
        return mit_namen(fuelle(Z['%s-%s' % (a, b)]['text'], p), F[a])
    A, B = F[a], F[b]
    satz, _ = handlung(a, b, s, F, D, H)
    sagte = wahl(['und sagte zu %s' % B['pron']['dat'], 'und sprach zu %s' % B['pron']['dat']], a, b, 'sagte')
    antwort = wahl(['antwortete', 'erwiderte', 'entgegnete'], a, b, 'antwort')
    return '%s %s: »%s«\n\n%s %s: »%s«' % (satz, sagte, p['licht'], gross(B['nom']), antwort, p['schatten'])


def main():
    basis = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    d = lambda *t: os.path.join(basis, 'daten', *t)
    F = lade(d('fantasy', 'de', 'figuren.yaml'))
    D = lade(d('fantasy', 'de', 'dinge.yaml'))
    H = lade(d('fantasy', 'de', 'handlungen.yaml'))
    P = lade(d('de', 'paare.yaml'))
    R = lade(d('de', 'richtungen.yaml'))
    zp = d('fantasy', 'de', 'szenen.yaml')
    Z = lade(zp) if os.path.exists(zp) else {}
    out = ['# Die zwanzig Begegnungen', '', '*Entwurf. Handlung aus `daten/fantasy/de/szenen.yaml`, Sprüche unverändert aus `daten/de/paare.yaml`.*', '']
    n = 0
    for a in EL:
        out += ['## %s' % F[a]['name'], '']
        for s in SCHRITTE:
            b = ziel(a, s)
            p = P['%s-%s' % (a, b)]
            out += ['### %s · %s' % (BUCHSTABEN[n], p['titel']),
                    '*%s → %s · %s · „%s“*' % (F[a]['name'], F[b]['name'], H[s]['name'], p['urteil']), '',
                    begegnung(a, b, s, F, D, H, P, Z), '']
            n += 1
    ziel_dir = os.path.join(basis, 'build', 'fantasy', 'de')
    os.makedirs(ziel_dir, exist_ok=True)
    with open(os.path.join(ziel_dir, 'begegnungen.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(out) + '\n')
    print('build/fantasy/de/begegnungen.md: %d Begegnungen' % n)

    # Kapitel (Tripel), soweit geschrieben
    kp = d('fantasy', 'de', 'kapitel.yaml')
    K = lade(kp) if os.path.exists(kp) else {}
    T = lade(d('de', 'tripel.yaml'))
    W = lade(d('fantasy', 'de', 'wendungen.yaml'))
    out = ['# Die Kapitel', '', '*Entwurf. Handlung aus `daten/fantasy/de/kapitel.yaml`, Sprüche unverändert aus `daten/de`.*', '']
    for nr in sorted(K):
        t = T[nr]; a, b, c = t['elemente']
        out += ['## %d · %s' % (nr, t['titel']),
                '*%s → %s → %s · %s %s · „%s“*' % (F[a]['name'], F[b]['name'], F[c]['name'], t['wendung'], W[t['wendung']]['name'], t['urteil']), '',
                mit_namen(fuelle(K[nr]['text'].strip(), t, P['%s-%s' % (a, b)], P['%s-%s' % (b, c)]), F[a]), '']
    with open(os.path.join(ziel_dir, 'kapitel.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(out) + '\n')
    print('build/fantasy/de/kapitel.md: %d Kapitel' % len(K))
    schreibe_tex(F, H, P, T, K, W, Z, ziel_dir)


# ---------------------------------------------------------------- LaTeX

VERB = {1: ('gibt', 'dat'), 4: ('nimmt', 'von'), 2: ('verlangt', 'von'), 3: ('widersetzt sich', 'dat')}


def satz_handlung(A, B, s):
    """'die Bäuerin gibt dem Schmied', 'der Schmied nimmt von der Bäuerin' …"""
    verb, fall = VERB[s]
    return '%s %s %s' % (A['nom'], verb, B['dat'] if fall == 'dat' else von(B))


def weiter(nr, x, y):
    """Reihenfolge der beiden Fortsetzungen aus daten/fantasy/fortsetzung.yaml (tools/fortsetzung.py);
    ohne Tabelle in Kreisreihenfolge."""
    if TAB is None:
        return x, y
    erste = TAB[nr]
    if erste not in (x, y):
        raise SystemExit('fortsetzung.yaml: %d → %d passt nicht' % (nr, erste))
    return (x, y) if erste == x else (y, x)


def wege(nr, x, y):
    """(zuvor, weiter): mit Weg II die beiden Vorgänger und Nachfolger, sonst (None, Weg I)."""
    if TAB2 is None:
        return None, weiter(nr, x, y)
    vor = (next(m for m in TAB2[0] if TAB2[0][m] == nr), next(m for m in TAB2[1] if TAB2[1][m] == nr))
    return vor, weiter2(nr)


def weiter2(nr):
    """Weg II (c-b-x / c-x-b) aus daten/fantasy/fortsetzung.yaml, weg2; ohne Tabelle None."""
    return None if TAB2 is None else (TAB2[0][nr], TAB2[1][nr])


import fortsetzung as _fs
TAB = _fs.lade_tabelle()
# Gedruckt wird Weg I (c-d-e / c-e-d, fortsetzung.yaml: erste): Auf ihm ergeben die Initialen den Heraklit-Satz
# (15.12.2026). Weg II (c-b-x / c-x-b, nach Jahreszeiten) bleibt in fortsetzung.yaml und tools/fortsetzung.py erhalten;
# mit GEDRUCKTER_WEG = 'II' wird er wieder gedruckt (dann müssen die Initialen neu verteilt werden).
GEDRUCKTER_WEG = 'I'


def _weg1():
    """Weg I als Paar (erste, zweite Empfehlung): die erste aus fortsetzung.yaml, die zweite ist die andere."""
    f1, f2 = {}, {}
    for n, (a, b, c) in _fs.TRIPEL.items():
        d, e = _fs.rest((a, b, c))
        k = [_fs.NR[(c, d, e)], _fs.NR[(c, e, d)]]
        if TAB[n] not in k:
            raise SystemExit('fortsetzung.yaml: %d → %d passt nicht' % (n, TAB[n]))
        f1[n], f2[n] = TAB[n], (k[1] if k[0] == TAB[n] else k[0])
    return f1, f2


TAB2 = _weg1() if GEDRUCKTER_WEG == 'I' and TAB is not None else _fs.lade_weg2()


def initiale(text, element):
    """Erster Buchstabe als farbige Initiale (lettrine) in der Farbe dessen, der beginnt:
    „Berta träumte …“ → \\initiale{Holz}{B}{erta} träumte …"""
    m = re.match(r'([A-ZÄÖÜ])([\wäöüß]*)', text)
    if not m:
        return text
    return '\\initiale{%s}{%s}{%s}%s' % (element, m.group(1), m.group(2), text[m.end():])


def tex(text):
    for a, b in (('\\', r'\textbackslash{}'), ('&', r'\&'), ('%', r'\%'), ('$', r'\$'), ('#', r'\#'), ('_', r'\_')):
        text = text.replace(a, b)
    return '\n\n'.join(' '.join(z.split()) for z in text.split('\n\n'))


def schritt(a, b):
    return (EL.index(b) - EL.index(a)) % 5


# Texte der Fantasy-Ausgabe, die das Werkzeug selbst schreibt (Verweise, Gruppen, Verzeichnis)
FTEXTE = {
    'de': {'dieweil': 'Was tun %s und %s derweil? Lies Begegnung %s oder %s.',
           'zurueck': 'Zurück: %s.',
           'bweiter': '\\textbf{Weiter im Buch der Begegnungen: Lies %s} oder %s.',
           'zuvor': 'Was geschah zuvor? Lies %s.',
           'weiter': 'Wie geht es weiter? Lies %s.',
           'weiterfett': '\\textbf{Wie geht es weiter? Lies im %(buch)s Buch die %(a)s} oder %(b)s.',
           'buch': {'Holz': ('Grüne', 'Grünen', 'vom Meierhof'), 'Feuer': ('Rote', 'Roten', 'aus der Schmiede'),
                    'Erde': ('Gelbe', 'Gelben', 'aus dem Kloster'), 'Metall': ('Weiße', 'Weißen', 'vom Rittergut'),
                    'Wasser': ('Blaue', 'Blauen', 'aus der Mühle')},
           'artikel': ('Der', 'Die', 'Das'), 'offen': 'noch nicht geschrieben'},
    'en': {'dieweil': "And %s and %s meanwhile? Read Encounter %s or %s.",
           'zurueck': 'Back: %s.',
           'bweiter': '\\textbf{On in the Book of Encounters: read %s}, or %s.',
           'zuvor': 'What happened before? Read %s.',
           'weiter': 'What happens next? Read %s.',
           'weiterfett': '\\textbf{What happens next? Read %(a)s in the %(buch)s Book}, or %(b)s.',
           'buch': {'Holz': ('Green', 'Green', 'from the Home Farm'), 'Feuer': ('Red', 'Red', 'from the Smithy'),
                    'Erde': ('Yellow', 'Yellow', 'from the Monastery'), 'Metall': ('White', 'White', "from the Knight's Estate"),
                    'Wasser': ('Blue', 'Blue', 'from the Mill')},
           'artikel': ('The', 'A', 'An'), 'offen': 'not yet written'},
}


def buchverweis(T, ft, sprache, nummern, fett=None):
    """„im Roten Buch die 15 oder 18“ / „15 or 18 in the Red Book“: Nummern nach dem Buch dessen, der beginnt."""
    gruppen = []
    for n in nummern:
        b = T[n]['elemente'][0]
        z = '\\geschichtennr{%d}' % n
        if n == fett:
            z = '\\textbf{%s}' % z
        if gruppen and gruppen[-1][0] == b:
            gruppen[-1][1].append(z)
        else:
            gruppen.append((b, [z]))
    teile = []
    for i, (b, zs) in enumerate(gruppen):
        if sprache == 'de':
            teile.append('im %s%s die %s' % (ft['buch'][b][1], ' Buch' if i == 0 else '', ' oder '.join(zs)))
        else:
            teile.append('%s in the %s Book' % (' or '.join(zs), ft['buch'][b][1]))
    oder = ' oder ' if sprache == 'de' else ' or '
    return teile[0] if len(teile) == 1 else ', '.join(teile[:-1]) + (',' if sprache == 'en' and len(teile) > 2 else '') + oder + teile[-1]


def buchkurz(T, ft, sprache, nummern):
    """„Grünes Buch 1 oder 2, Rotes 12 oder 21“ / „Green Book 1 or 2, Red 12 or 21“."""
    gruppen = []
    for n in nummern:
        b = T[n]['elemente'][0]
        z = '\\geschichtennr{%d}' % n
        if gruppen and gruppen[-1][0] == b:
            gruppen[-1][1].append(z)
        else:
            gruppen.append((b, [z]))
    oder = ' oder ' if sprache == 'de' else ' or '
    # „Buch“ nur beim ersten, wie in buchverweis, damit die Zeile nicht umbricht
    return ', '.join('%s%s %s' % (ft['buch'][b][0] + ('s' if sprache == 'de' else ''),
                                  (' Buch' if sprache == 'de' else ' Book') if i == 0 else '', oder.join(zs))
                     for i, (b, zs) in enumerate(gruppen))


def _bwege():
    """Die beiden Wege durch das Buch der Begegnungen (fortsetzung.yaml, begegnungen: klein, gross), geprüft."""
    d = yaml.safe_load(open(os.path.join(os.path.dirname(__file__), '..', 'daten', 'fantasy', 'fortsetzung.yaml'), encoding='utf-8'))
    wege = (d['begegnungen']['klein'], d['begegnungen']['gross'])
    paar = {}
    n = 0
    for a in EL:
        for s in SCHRITTE:
            paar[BUCHSTABEN[n]] = (a, ziel(a, s))
            n += 1
    for w in wege:
        assert sorted(w) == sorted(BUCHSTABEN), w
        for i in range(20):
            x, y = paar[w[i]], paar[w[(i + 1) % 20]]
            assert x[1] == y[0], (w, w[i], w[(i + 1) % 20])
        assert all(w[(w.index(c) + 1) % 20] != wege[0][(wege[0].index(c) + 1) % 20] for c in w) or w == wege[0], 'beide Wege gleich bei ' + w
    return wege


def schreibe_tex(F, H, P, T, K, W, Z, ziel_dir, sprache='de'):
    ft = FTEXTE[sprache]
    BWEGE = _bwege()
    if sprache == 'de':
        namen, fu, nenne = mit_namen, fuelle, (lambda x: F[x]['name'])
        wer_satz = lambda A, B, s: satz_handlung(A, B, s)
    else:
        namen, fu, nenne = mit_namen_en, fuelle_en, (lambda x: 'the ' + F[x]['name'].lower())
        wer_satz = lambda A, B, s: '%s %s %s' % (A['nom'], TEXTE['en']['verb'][s], B['nom'])
    buchstabe = {}
    n = 0
    for a in EL:
        for s in SCHRITTE:
            buchstabe['%s-%s' % (a, ziel(a, s))] = BUCHSTABEN[n]
            n += 1
    # Begegnungen
    out = []
    for a in EL:
        out.append('\\figurengruppe{%s %s}' % (F[a]['name'], F[a]['vorname']))
        for s in SCHRITTE:
            b = ziel(a, s)
            k = '%s-%s' % (a, b)
            p = P[k]
            out.append('\\elemente{%s}{%s}{}' % (a, b))
            out.append('\\begegnung{%s}{%s}{%s}{%s}' % (buchstabe[k], p['titel'], gross(wer_satz(F[a], F[b], s)), p['urteil']))
            out.append(initiale(tex(namen(fu(Z[k]['text'], p), F[a])), a) if k in Z else '')
            rest = [x for x in EL if x not in (a, b)]
            nummern = [n for n in sorted(T) if sorted(T[n]['elemente']) == sorted(rest)]
            nummern.sort(key=lambda n: (EL.index(T[n]['elemente'][0]), n))
            out.append('\\begegnungsende{%s\\par %s}' % (
                ft['bweiter'] % tuple('\\begegnungsnr{%s}' % w[(w.index(buchstabe[k]) + 1) % 20] for w in BWEGE),
                ft['zurueck'] % buchkurz(T, ft, sprache, nummern)))
    with open(os.path.join(ziel_dir, 'begegnungen.tex'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(out) + '\n')
    # Geschichten
    out = []
    gruppe = None
    for nr in sorted(T):
        t = T[nr]; a, b, c = t['elemente']
        if a != gruppe:
            # fünf Bücher in den Farben der Höfe statt „Bäuerin Berta beginnt“ (14.12.2026)
            out.append('\\geschichtenbuch{%s}{%s}' % (ft['buch'][a][0], ft['buch'][a][2]))
            gruppe = a
        d, e = [x for x in EL if x not in (a, b, c)]
        ergaenzung = ft['dieweil'] % (
            nenne(d), nenne(e), '\\begegnungsnr{%s}' % buchstabe['%s-%s' % (d, e)], '\\begegnungsnr{%s}' % buchstabe['%s-%s' % (e, d)])
        # Fortsetzung: Wer zuletzt an der Reihe war, beginnt die nächste Geschichte mit den beiden,
        # die bisher zugesehen haben (die volle Ziehung a b c d e um zwei Stellen weitergedreht).
        # Reihenfolge wie bei den Begegnungen: c-d-e gehört zu d-e, c-e-d zu e-d.
        nach = {tuple(T[m]['elemente']): m for m in T}
        vor, nach_ = wege(nr, nach[(c, d, e)], nach[(c, e, d)])
        if vor:
            ergaenzung += '\\\\ ' + ft['zuvor'] % buchverweis(T, ft, sprache, list(vor))
        # die erste Empfehlung fett, wie im Orakel: wer ihr immer folgt, liest alle sechzig
        # beide Empfehlungen beginnen mit derselben Figur (c), zeigen also ins selbe Buch
        assert T[nach_[0]]['elemente'][0] == T[nach_[1]]['elemente'][0] == c
        # fett: „Wie geht es weiter? Lies im Gelben Buch die 29“, nicht fett: „oder 33“ (Jan, 14.12.2026)
        ergaenzung += '\\\\ ' + ft['weiterfett'] % {'buch': ft['buch'][c][1], 'a': '\\geschichtennr{%d}' % nach_[0], 'b': '\\geschichtennr{%d}' % nach_[1]}
        wer = '%s, %s' % (gross(wer_satz(F[a], F[b], schritt(a, b))), wer_satz(F[b], F[c], schritt(b, c)))
        out.append('\\elemente{%s}{%s}{%s}' % (a, b, c))
        out.append('\\geschichte{%d}{%s}{%s}{%s %s}{%s}' % (nr, t['titel'], wer, t['wendung'], W[t['wendung']]['name'] if W else '', t['urteil']))
        if nr in K:
            out.append(initiale(tex(namen(fu(K[nr]['text'].strip(), t, P['%s-%s' % (a, b)], P['%s-%s' % (b, c)]), F[a])), a))
        else:
            out.append('\\emph{(%s)}' % ft['offen'])
        out.append('\\ergaenzend{%s}' % ergaenzung)
    with open(os.path.join(ziel_dir, 'kapitel.tex'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(out) + '\n')
    # Verzeichnis: wer mit wem → Nummer bzw. Buchstabe
    out = []
    for a in EL:
        zeilen = []
        vorher = [None, None]
        for nr in sorted(T):
            t = T[nr]
            if t['elemente'][0] == a:
                # im Verzeichnis der kleine Schild der Figur statt ihres Namens
                n1, n2, n3 = ('\\figur{%s}' % x for x in t['elemente'])
                z1 = '\\dito' if n1 == vorher[0] else n1
                z2 = '\\dito' if (n1, n2) == tuple(vorher) else n2
                vorher = [n1, n2]
                zeilen.append('%s & %s & %s & \\geschichtenlink{%d}{%s}\\\\' % (z1, z2, n3, nr, t['titel']))
        out.append('\\verzeichnisgruppe{%s}' % F[a]['name'])
        out += zeilen
        out.append('\\verzeichnisende')
    out.append('\\begegnungsverzeichnis')
    for a in EL:
        for i, s in enumerate(SCHRITTE):
            b = ziel(a, s)
            k = '%s-%s' % (a, b)
            out.append('%s & %s & \\begegnungslink{%s}{%s}\\\\' % ('\\dito' if i else '\\figur{%s}' % a, '\\figur{%s}' % b, buchstabe[k], P[k]['titel']))
    out.append('\\verzeichnisende')
    with open(os.path.join(ziel_dir, 'verzeichnis.tex'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(out) + '\n')
    # Alphabetisches Verzeichnis aller Titel (Anhang): „Nest, Das“, sortiert ohne Artikel und ohne Umlaute
    def schluessel(titel):
        teile = titel.split(' ', 1)
        if len(teile) == 2 and teile[0] in ft['artikel']:
            return teile[1], '%s, %s' % (teile[1], teile[0])
        return titel, titel
    eintraege = []
    for nr in T:
        s, anzeige = schluessel(T[nr]['titel'])
        eintraege.append((s, anzeige, '\\geschichtennr{%d}' % nr))
    for k, l in buchstabe.items():
        s, anzeige = schluessel(P[k]['titel'])
        eintraege.append((s, anzeige, '\\begegnungsnr{%s}' % l))
    norm = lambda s: s.lower().translate(str.maketrans('äöüß', 'aous'))
    out, zuletzt = [], None
    for s, anzeige, link in sorted(eintraege, key=lambda e: norm(e[0])):
        anfang = norm(s)[0].upper()
        if anfang != zuletzt:
            out.append('\\alphabetbuchstabe{%s}' % anfang)
            zuletzt = anfang
        out.append('\\alphabeteintrag{%s}{%s}' % (anzeige, link))
    with open(os.path.join(ziel_dir, 'alphabet.tex'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(out) + '\n')
    print('build/fantasy/%s/*.tex: Begegnungen, Geschichten, Verzeichnis' % sprache)
    schreibe_tafel(ziel_dir, sprache)


# Rätseltafel (letzte Seite der Fantasy-Ausgabe): ein Kästchen je Initiale auf dem fetten Weg ab Geschichte 1 (so wie er
# unter den Geschichten gedruckt ist, also mit Weg II dessen erste Empfehlung),
# zeilenweise nach Wörtern, ohne Kommentar. Der Satz steht hier nur, um Zeilen und Wortlängen zu bilden und um ihn
# gegen die erzeugten Initialen zu prüfen; in das Buch kommen nur leere Kästchen.
TAFEL = {'de': ['DER WEG HINAUF', 'UND HINAB IST', 'EIN UND DERSELBE', 'WAS DU SUCHST', 'BIST DU SELBST'],
         'en': ['THE WAY UP AND', 'THE WAY DOWN ARE', 'ONE AND THE SAME', 'WHAT YOU SEEK', 'IS IN YOURSELF']}


def schreibe_tafel(ziel_dir, sprache):
    zeilen = TAFEL[sprache]
    ini = re.findall(r'\\initiale\{\w+\}\{(.)\}', open(os.path.join(ziel_dir, 'kapitel.tex'), encoding='utf-8').read())
    n, weg = 1, ''
    for _ in range(60):
        weg += ini[n - 1]
        n = TAB2[0][n] if TAB2 is not None else TAB[n]   # der gedruckte fette Weg (erste Empfehlung des gedruckten Wegs)
    if weg != ''.join(zeilen).replace(' ', ''):
        print('WARNUNG: Rätseltafel (%s) passt nicht mehr zu den Initialen: %s' % (sprache, weg))
    b, h, abst, wort = 0.62, 0.84, 0.1, 0.42      # Kästchen etwa in den Proportionen eines Großbuchstabens (cm)
    out = ['\\begin{tikzpicture}[line width=0.5pt]']
    for z, zeile in enumerate(zeilen):
        woerter = zeile.split()
        breite = sum(len(w) for w in woerter) * (b + abst) - abst + (len(woerter) - 1) * wort
        x = -breite / 2
        y = -z * (h + 0.38)
        for w in woerter:
            for _ in w:
                out.append('\\draw[rounded corners=0.6pt] (%.3f,%.3f) rectangle ++(%.2f,%.2f);' % (x, y, b, h))
                x += b + abst
            x += wort - abst
    out.append('\\end{tikzpicture}')
    with open(os.path.join(ziel_dir, 'tafel.tex'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(out) + '\n')


def fantasy_en(basis):
    """Englische Fantasy-Ausgabe (main-fantasy-en.tex): dieselben Dateien aus daten/fantasy/en und daten/en."""
    d = lambda *t: os.path.join(basis, 'daten', *t)
    F = lade(d('fantasy', 'en', 'figuren.yaml'))
    P, T = lade(d('en', 'paare.yaml')), lade(d('en', 'tripel.yaml'))
    K, Z = lade(d('fantasy', 'en', 'kapitel.yaml')), lade(d('fantasy', 'en', 'szenen.yaml'))
    ziel_dir = os.path.join(basis, 'build', 'fantasy', 'en')
    os.makedirs(ziel_dir, exist_ok=True)
    schreibe_tex(F, None, P, T, K, None, Z, ziel_dir, 'en')


# ---------------------------------------------------------------- Geschichten im Orakel-Buch

# Für main.tex / main-en.tex mit \def\mitgeschichten{1}: nach jedem Paar und Tripel eine Seite mit der
# Geschichte bzw. Begegnung. Eine Datei je Eintrag in build/fantasy/<sprache>/einzeln/.
TEXTE = {
    'de': {'verb': {1: 'gibt', 4: 'nimmt von', 2: 'verlangt von', 3: 'widersetzt sich'},
           'dieweil2': 'Was tun %s und %s währenddessen? Lies %s oder %s.',
           'dieweil3': 'Zurück zu %s, %s und %s: Lies %s oder %s.',
           'zuvor': 'Was geschah zuvor? Lies %s oder %s.',
           'steht': '%s steht für %s',
           'figur': '%s beginnt die Geschichten %s bis %s und die Begegnungen %s und %s.',
           'weiter': 'Wie geht es weiter? Lies %s oder %s.'},
    'en': {'verb': {1: 'gives to', 4: 'takes from', 2: 'demands of', 3: 'resists'},
           'dieweil2': 'What are %s and %s doing meanwhile? Read %s or %s.',
           'dieweil3': 'Back to %s, %s and %s: read %s or %s.',
           'zuvor': 'What happened before? Read %s or %s.',
           'steht': '%s stands for %s',
           'figur': '%s begins the stories %s to %s and the encounters %s and %s.',
           'weiter': 'What happens next? Read %s or %s.'},
}


E_NAME = {'de': {'Holz': 'das Holz', 'Feuer': 'das Feuer', 'Erde': 'die Erde', 'Metall': 'das Metall', 'Wasser': 'das Wasser'},
          'en': {'Holz': 'wood', 'Feuer': 'fire', 'Erde': 'earth', 'Metall': 'metal', 'Wasser': 'water'}}


def mit_namen_en(text, X):
    """English: 'the knight' → 'Rüdiger', "the knight's" → "Rüdiger's" in stories that X begins."""
    t, n = X['name'].lower(), X['vorname']
    return re.sub(r"\b[Tt]he %s\b" % re.escape(t), n, text)


def fuelle_en(vorlage, p, pa=None, pb=None):
    text = fuelle(vorlage, p, pa, pb)
    # “Come.” she said → “Come,” she said
    return re.sub(r'\.”(\s+[a-z])', r',”\1', text)


def einzeln(sprache, basis):
    d = lambda *t: os.path.join(basis, 'daten', *t)
    pf = d('fantasy', sprache, 'figuren.yaml')
    if not os.path.exists(pf):
        return
    F = lade(pf)
    P = lade(d(sprache, 'paare.yaml'))
    T = lade(d(sprache, 'tripel.yaml'))
    kp, zp = d('fantasy', sprache, 'kapitel.yaml'), d('fantasy', sprache, 'szenen.yaml')
    K = lade(kp) if os.path.exists(kp) else {}
    Z = lade(zp) if os.path.exists(zp) else {}
    tx = TEXTE[sprache]
    if sprache == 'de':
        namen, fu = mit_namen, fuelle
        nenne = lambda x: F[x]['name']
        satz = lambda A, B, s: satz_handlung(A, B, s)
    else:
        namen, fu = mit_namen_en, fuelle_en
        nenne = lambda x: 'the ' + F[x]['name'].lower()
        def satz(A, B, s):
            return '%s %s %s' % (A['nom'], tx['verb'][s], B['nom'])
    buchstabe = {}
    n = 0
    for a in EL:
        for s in SCHRITTE:
            buchstabe['%s-%s' % (a, ziel(a, s))] = BUCHSTABEN[n]
            n += 1
    plink = lambda k: '\\hyperlink{paar:%s}{%s}' % (k, buchstabe[k])
    tlink = lambda m: '\\hyperlink{spruch:%d}{%d}' % (m, m)
    ziel_dir = os.path.join(basis, 'build', 'fantasy', sprache, 'einzeln')
    os.makedirs(ziel_dir, exist_ok=True)
    nach = {tuple(T[m]['elemente']): m for m in T}
    zahl = 0
    for nr in sorted(T):
        t = T[nr]; a, b, c = t['elemente']
        de, e = [x for x in EL if x not in (a, b, c)]
        if nr in K:
            text = initiale(tex(namen(fu(K[nr]['text'].strip(), t, P['%s-%s' % (a, b)], P['%s-%s' % (b, c)]), F[a])), a)
            zahl += 1
        else:
            text = '\\emph{(%s)}' % ('noch nicht geschrieben' if sprache == 'de' else 'not yet written')
        wer = '%s, %s' % (gross(satz(F[a], F[b], schritt(a, b))), satz(F[b], F[c], schritt(b, c)))
        vor, nach_ = wege(nr, nach[(c, de, e)], nach[(c, e, de)])
        verweis = tx['dieweil2'] % (nenne(de), nenne(e), plink('%s-%s' % (de, e)), plink('%s-%s' % (e, de)))
        if vor:
            verweis += '\\\\ ' + tx['zuvor'] % tuple(map(tlink, vor))
        # die erste Empfehlung fett: wer ihr immer folgt, liest alle sechzig
        verweis += '\\\\ ' + tx['weiter'] % ('\\textbf{%s}' % tlink(nach_[0]), tlink(nach_[1]))
        with open(os.path.join(ziel_dir, 'tripel-%d.tex' % nr), 'w', encoding='utf-8') as f:
            # unter der Geschichte die drei Wappen, klein; die Zeile „wer an wem“ entfällt im Buch
            f.write('\\orakelgeschichte{%s}{}{%s}\n%s\n\n\\vfill{\\centering\\dreiwappen{%s}{%s}{%s}\\par}\n\\orakelgeschichteende\n'
                    % (t['titel'], verweis, text, a, b, c))
    for a in EL:
        for s in SCHRITTE:
            b = ziel(a, s)
            k = '%s-%s' % (a, b)
            p = P[k]
            if k in Z:
                text = initiale(tex(namen(fu(Z[k]['text'], p), F[a])), a)
                zahl += 1
            else:
                text = '\\emph{(%s)}' % ('noch nicht geschrieben' if sprache == 'de' else 'not yet written')
            rest = [x for x in EL if x not in (a, b)]
            nummern = [m for m in sorted(T) if sorted(T[m]['elemente']) == sorted(rest)]
            links = [tlink(m) for m in nummern]
            verweis = tx['dieweil3'] % (*(nenne(x) for x in rest), ', '.join(links[:-1]), links[-1])
            wer = gross(satz(F[a], F[b], s))
            with open(os.path.join(ziel_dir, 'paar-%s.tex' % k), 'w', encoding='utf-8') as f:
                # unter der Begegnung das Allianzwappen der beiden; die Zeile „wer an wem“ entfällt im Buch
                f.write('\\orakelgeschichte{%s}{}{%s}\n%s\n\n\\vfill{\\centering\\allianzwappen{%s}{%s}{%s}{%s}{%s}{%s}\\par}\n\\orakelgeschichteende\n'
                        % (p['titel'], verweis, text, a, F[a]['vorname'][0], F[a]['motto'], b, F[b]['vorname'][0], F[b]['motto']))
    # Die fünf Hauptfiguren: einzeln beim Element (Orakel mit Geschichten), gesammelt im Prolog (Fantasy-Ausgabe)
    pp = d('fantasy', sprache, 'portraets.yaml')
    if os.path.exists(pp):
        PO = lade(pp)
        alle = []
        for a in EL:
            roh = re.sub(r'\*(.+?)\*', r'\\emph{\1}', tex(PO[a]['text'].strip()))
            alle.append(re.sub(r'^(\S+ \S+)', r'\\textsc{\1}', roh))
            text = initiale(roh, a)
            titel = '%s %s' % (F[a]['name'], F[a]['vorname'])
            eigene = [m for m in sorted(T) if T[m]['elemente'][0] == a]
            begeg = [buchstabe['%s-%s' % (a, ziel(a, s))] for s in SCHRITTE]
            paare_von = sorted(('%s-%s' % (a, ziel(a, s)) for s in SCHRITTE), key=lambda k: buchstabe[k])
            er = (F[a]['pron']['nom'] if sprache == 'de' else {'Holz': 'she', 'Wasser': 'she'}.get(a, 'he')).capitalize()
            # zwei Fassungen: einzeln/ fürs Orakel (Verweise auf Tripel und Paare),
            # held/ für die Fantasy-Ausgabe (Verweise auf Geschichten und Begegnungen)
            flink = lambda k: '\\begegnungsnr{%s}' % buchstabe[k]
            glink = lambda m: '\\hyperlink{geschichte:%d}{%d}' % (m, m)
            for ordner, tl, pl in (('einzeln', tlink, plink), ('held', glink, flink)):
              verweis = tx['figur'] % (er, tl(eigene[0]), tl(eigene[-1]),
                                       ', '.join(pl(k) for k in paare_von[:-1]), pl(paare_von[-1]))
              os.makedirs(os.path.join(basis, 'build', 'fantasy', sprache, ordner), exist_ok=True)
              with open(os.path.join(basis, 'build', 'fantasy', sprache, ordner, 'figur-%s.tex' % a), 'w', encoding='utf-8') as f:
                # unter dem Text das Wappen: Schild in der Farbe des Elements, Pentagramm, Anfangsbuchstabe des Vornamens
                f.write('\\orakelgeschichte{\\verz{}{%s}{figur:%s}\\hypertarget{figur:%s}{%s}}{%s}{%s}\n%s\n\n\\figurende{\\wappen{%s}{%s}{%s}}\n'
                        % (titel, a, a, titel, tx['steht'] % (F[a]['nom'][0].upper() + F[a]['nom'][1:], E_NAME[sprache][a]), verweis, text,
                           a, F[a]['vorname'][0], F[a]['motto']))
        with open(os.path.join(basis, 'build', 'fantasy', sprache, 'figuren.tex'), 'w', encoding='utf-8') as f:
            f.write('\n\n'.join(alle) + '\n\n')
    print('build/fantasy/%s/einzeln/: %d Texte für das Orakel-Buch' % (sprache, zahl))


if __name__ == '__main__':
    main()
    _basis = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for _sp in ('de', 'en'):
        einzeln(_sp, _basis)
    fantasy_en(_basis)
    _fs.bilder()
