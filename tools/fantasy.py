#!/usr/bin/env python3
"""Fantasy-Ausgabe: erzeugt aus Figuren, Dingen und Handlungen (daten/fantasy/de)
und den Sprüchen des Orakels (daten/de) die Begegnungen (Paare) als Entwurf.

Aufruf: python3 tools/fantasy.py   → build/fantasy/de/begegnungen.md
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
    """Ding eines anderen, eindeutig: 'das Schwert des Ritters' bzw. 'einen Rat von der Hexe'."""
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


def begegnung(a, b, s, F, D, H, P, Z=None):
    p = P['%s-%s' % (a, b)]
    if Z and '%s-%s' % (a, b) in Z:
        return fuelle(Z['%s-%s' % (a, b)]['text'], p)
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
                fuelle(K[nr]['text'].strip(), t, P['%s-%s' % (a, b)], P['%s-%s' % (b, c)]), '']
    with open(os.path.join(ziel_dir, 'kapitel.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(out) + '\n')
    print('build/fantasy/de/kapitel.md: %d Kapitel' % len(K))


if __name__ == '__main__':
    main()
