"""Karten des Atlas: bilder/atlas/karte-*.jpg aus der Textur des Globus (bilder/atlas/globus-vegetation.jpg)
und den Orten, Wegen und Namen in daten/atlas/de/globus.yaml. Flächentreue Azimutalprojektion, Norden oben.

    python3 tools/atlas_karten.py [name …]      braucht numpy und Pillow; die fertigen Karten liegen im Repository
"""
import math, os, sys, yaml
import numpy as np
from PIL import Image, ImageDraw, ImageFont

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BILD = os.path.join(WURZEL, 'bilder', 'atlas')
lade = lambda f: yaml.safe_load(open(os.path.join(WURZEL, 'daten', 'atlas', 'de', f), encoding='utf-8'))
G, R = lade('globus.yaml'), lade('raeume.yaml')
N = 1900                                    # Pixel; bei 118 mm Breite rund 400 dpi
MEILEN_JE_GRAD = 2 * math.pi * 812.5 / 360

def schrift(g, kursiv=False, fett=False):
    f = 'texgyrepagella-%s.otf' % ('italic' if kursiv else 'bold' if fett else 'regular')
    for d in ('/usr/share/texmf/fonts/opentype/public/tex-gyre', '/usr/share/texlive/texmf-dist/fonts/opentype/public/tex-gyre'):
        if os.path.exists(os.path.join(d, f)): return ImageFont.truetype(os.path.join(d, f), g)
    return ImageFont.load_default(g)

def vek(lo, la):
    lo, la = math.radians(lo), math.radians(la)
    return np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])

def karte(name, k):
    clon, clat, ber = k['mitte'][0], k['mitte'][1], math.radians(k['radius'])
    W, H = N, int(N * k.get('hoehe', 1.0))
    T = np.asarray(Image.open(os.path.join(BILD, 'globus-vegetation.jpg')).convert('RGB'))
    TH, TW = T.shape[:2]
    c = vek(clon, clat); o = math.radians(clon); e = np.array([-math.sin(o), math.cos(o), 0]); n = np.cross(c, e)
    s = 2 * math.sin(ber / 2)                               # halbe Kartenbreite in der Projektion
    X, Y = np.meshgrid(np.linspace(-1, 1, W) * s, -np.linspace(-1, 1, H) * s * H / W)
    r = np.hypot(X, Y); aus = r > 2 * math.sin(min(math.pi, ber if k.get('rund') else math.pi) / 2)
    a = 2 * np.arcsin(np.clip(r / 2, 0, 1)); q = np.where(r > 1e-9, np.sin(a) / np.maximum(r, 1e-9), 1)
    P = np.cos(a)[..., None] * c + (q * X)[..., None] * e + (q * Y)[..., None] * n
    u = (np.degrees(np.arctan2(P[..., 1], P[..., 0])) + 180) / 360 * TW - .5
    v = (90 - np.degrees(np.arcsin(np.clip(P[..., 2], -1, 1)))) / 180 * TH - .5
    u0, v0 = np.floor(u).astype(int), np.floor(v).astype(int); fu, fv = (u - u0)[..., None], (v - v0)[..., None]
    t = lambda i, j: T[np.clip(j, 0, TH - 1), i % TW].astype(float)
    B = (t(u0, v0) * (1 - fu) + t(u0 + 1, v0) * fu) * (1 - fv) + (t(u0, v0 + 1) * (1 - fu) + t(u0 + 1, v0 + 1) * fu) * fv
    B[aus] = 255
    im = Image.fromarray(B.astype('uint8')); d = ImageDraw.Draw(im)
    def pr(lo, la):
        p = vek(lo, la); z = math.acos(max(-1, min(1, p @ c))); x, y = p @ e, p @ n; l = math.hypot(x, y) or 1
        k_ = 2 * math.sin(z / 2) / l / s
        return W / 2 + W / 2 * k_ * x, H / 2 - W / 2 * k_ * y, z
    drin = lambda x, y, z, rand=30: rand < x < W - rand and rand < y < H - rand and (z < ber * .985 if k.get('rund') else z < math.pi * .9)
    # Platz für den Maßstab von vornherein freihalten; auf runden Karten bleibt die Schrift im Kreis
    m = k.get('massstab', 200); w_ = W / 2 / s * math.radians(m / MEILEN_JE_GRAD)
    belegt = [] if k.get('rund') else [(0, H - 115, w_ + 65, H)]
    im_kreis = lambda b: not k.get('rund') or max(math.hypot(x - W / 2, y - H / 2) for x in b[::2] for y in b[1::2]) < W / 2 - 6
    frei = lambda b: im_kreis(b) and 8 < b[0] and b[2] < W - 8 and 8 < b[1] and b[3] < H - 8 and not any(b[0] < q[2] and q[0] < b[2] and b[1] < q[3] and q[1] < b[3] for q in belegt)
    def wort(x, y, text, f, farbe, anker='mm', muss=False):
        b = d.textbbox((x, y), text, font=f, anchor=anker); b = (b[0] - 6, b[1] - 4, b[2] + 6, b[3] + 4)
        if not frei(b): return False
        d.text((x, y), text, font=f, fill=farbe, anchor=anker, stroke_width=5, stroke_fill=(255, 255, 255)); belegt.append(b); return True
    # Orte: erst die Punkte, dann die Namen dort, wo Platz ist
    rad = 25; fz = schrift(30, fett=True); fn = schrift(34)
    punkte = [(i, o['name'], *pr(*o['ort'])) for i, o in G['orte'].items()]
    punkte = [p for p in punkte if drin(p[2], p[3], p[4]) and (k.get('rund') or p[2] > w_ + 95 or p[3] < H - 145)]
    if k.get('orte', True):
        for i, na, x, y, z in punkte: belegt.append((x - rad, y - rad, x + rad, y + rad))
        for i, na, x, y, z in punkte:
            eigen = i in k.get('nummern', G['orte'])
            d.ellipse((x - rad, y - rad, x + rad, y + rad), fill=(255, 255, 255) if eigen else (225, 225, 220), outline=(30, 30, 30), width=3)
            d.text((x, y), str(i), font=fz, fill=(20, 20, 20), anchor='mm')
        if k.get('namen', True):
            for i, na, x, y, z in punkte:
                for dx, dy, an in ((rad + 8, 0, 'lm'), (-rad - 8, 0, 'rm'), (0, rad + 8, 'mt'), (0, -rad - 8, 'mb'), (rad, rad, 'lt'), (-rad, rad, 'rt'), (rad, -rad, 'lb'), (-rad, -rad, 'rb')):
                    if wort(x + dx, y + dy, na, fn, (20, 20, 20), an): break
                else: print(name, 'kein Platz für', i, na)
    # Landschaften: Meere blau, Gebirge und Gipfel braun, alles kursiv
    for art, gr, farbe in k.get('schrift', [['meere', 42, [30, 70, 130]], ['gebirge', 36, [95, 60, 30]], ['inseln', 34, [40, 40, 40]]]):
        fk = schrift(gr, kursiv=True); schon = set()
        for x_ in G['namen'][art]:
            if not x_['name'] or (x_['name'] in schon): continue
            x, y, z = pr(*x_['ort'])
            if not drin(x, y, z): continue
            for dy in (0, 50, -50, 95, -95, 140, -140):
                if wort(x, y + dy, x_['name'], fk, tuple(farbe)): schon.add(x_['name']); break
    for text, lo, la in k.get('worte', []):
        x, y, z = pr(lo, la); wort(x, y, text, schrift(46, kursiv=True), (60, 50, 40))
    # Maßstab
    if not k.get('rund'):
        x0, y0 = 40, H - 45
        d.rectangle((x0 - 16, y0 - 62, x0 + w_ + 16, y0 + 18), fill=(255, 255, 255)); d.rectangle((x0, y0 - 6, x0 + w_, y0 + 2), fill=(30, 30, 30))
        d.text((x0 + w_ / 2, y0 - 14), '%d Meilen' % m, font=schrift(32), fill=(20, 20, 20), anchor='mb')
        d.rectangle((0, 0, W - 1, H - 1), outline=(30, 30, 30), width=4)
    else:
        z = 2 * math.sin(ber / 2) / s * W / 2; d.ellipse((W / 2 - z + 2, H / 2 - z + 2, W / 2 + z - 2, H / 2 + z - 2), outline=(30, 30, 30), width=5)
    im.save(os.path.join(BILD, 'karte-%s.jpg' % name), quality=88, dpi=(400, 400)); print('karte-%s.jpg' % name, im.size)

if __name__ == '__main__':
    for name, k in R['karten'].items():
        if not sys.argv[1:] or name in sys.argv[1:]: karte(name, k)
