"""Lädt das Geländemodell des Mondes (gelaende.npz, klima.npz) und stellt die Arbeitsdateien der alten Skripte wieder her.

    from gelaende import lade; Z = lade()      Z['S'] Punkte auf der Einheitskugel, Z['h'] Höhe (1 = 2000 m), Z['oz'] Meer …
    python3 globus/gelaende/gelaende.py /tmp/g      schreibt netz.npz, veg.npz, sandmeer.npz, klima.npz dorthin

Das Gitter hat 700.000 Punkte auf einer Fibonacci-Spirale und wird deshalb gerechnet statt gespeichert.
Wichtige Felder: h Höhe, oz Meer, nb Nachbarn, rec Abflussrichtung, eis, sumpf, sand, salz, can Schlucht, TS/HS Temperatur und
Regen, veg Vegetation (Nummern wie VEG in ../index.html, gerechnet in skripte/veg.py), steinmeer, steinmeer_oase (Nummer der Kulisse).
"""
import os, sys
import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))

def gitter(n=700000):
    i = np.arange(n) + .5; z = 1 - 2 * i / n; r = np.sqrt(1 - z * z); w = np.pi * (3 - 5 ** .5) * i
    return np.c_[r * np.cos(w), r * np.sin(w), z]

def lade():
    F = np.load(os.path.join(HIER, 'gelaende.npz')); Z = {k: F[k] for k in F.files if k != 'nb_delta'}
    Z['S'] = gitter(); n = len(Z['S']); Z['nb'] = (F['nb_delta'] + np.arange(n)[:, None]).astype('int32')
    Z['dd'] = np.linalg.norm(Z['S'][:, None] - Z['S'][Z['nb']], axis=2).astype('float32')
    return Z

if __name__ == '__main__':
    ziel = sys.argv[1]; os.makedirs(ziel, exist_ok=True); Z = lade(); p = lambda f: os.path.join(ziel, f)
    np.savez(p('veg.npz'), v=Z.pop('veg').astype(int), wild=Z.pop('veg_wild').astype(int), see=Z.pop('veg_see'), kult=Z.pop('veg_kult'))
    np.savez(p('sandmeer.npz'), m=Z.pop('steinmeer'), oase=Z.pop('steinmeer_oase').astype(int))
    np.savez(p('netz.npz'), **Z); np.savez(p('klima.npz'), **np.load(os.path.join(HIER, 'klima.npz')))
    print('netz.npz, veg.npz, sandmeer.npz, klima.npz in', ziel)
