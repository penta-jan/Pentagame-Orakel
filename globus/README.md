# Globus von Pentagonien

Der drehbare Globus mit den sechzig Kulissen, Wegen, Handelsrouten, Klimazonen und Namen. Derselbe Stand läuft als Artefakt auf claude.ai.

- **Ansehen:** `python3 -m http.server` in diesem Ordner, dann `http://localhost:8000` (braucht Netz für three.js und die Schriften).
- **Texte und Wege ändern:** in `daten/atlas/de/` (`wege.yaml`, `reisefuehrer.yaml`, `wasser.yaml`, `markt.yaml`, `handel.yaml`), dann
  `make globus`. Das schreibt `daten.json` und `namen.json` hier und `daten/atlas/de/globus.yaml` für den Atlas neu.
- **Steckbriefe, Lage der Kulissen, Linien der Wege, Namen der Landschaften:** in `daten/atlas/de/grundlage/` (`daten_v27.json`,
  `namen_v27.json`, noch in Kilometern), danach `make globus`.
- Das Artefakt wird dadurch nicht von selbst neu; es muss danach aktualisiert werden.

| Datei | Inhalt |
|---|---|
| `index.html` | Programm und Darstellung |
| `daten.json`, `namen.json` | erzeugt von `tools/globus.py`, nicht von Hand ändern |
| `vegetation.jpg`, `zonen.jpg`, `karte.jpg`, `barrieren.jpg` | Texturen (4096 × 2048, Länge −180° bis 180°); `vegetation.jpg` ist auch die Vorlage der Atlaskarten |
| `g_*.png` | Ebenen der Namen (Länder, Wälder, Steppen, Gebirge, Küsten, Meere) |
| `jahr/` | Monatskarten: `t_*.jpg` Temperatur, `s_*.png` Schnee und Packeis |
| `gelaende/` | Geländemodell: `gelaende.py` lädt es und stellt die Arbeitsdateien wieder her |
| `gelaende/jahreszeiten.py` | rechnet Temperatur, Schnee und Packeis je Monat (`bilder`) und den Schnee auf den Pässen (`paesse`) |
| `gelaende/skripte/` | Arbeitsskripte, mit denen Gelände, Klima, Flüsse, Vegetation, Steinmeer, Watt und Einwohnerzahlen entstanden sind |

Die Arbeitsskripte sind als Beleg abgelegt, nicht als fertiges Programm: Sie bauen aufeinander auf, enthalten feste Pfade (`/tmp/g`) und
liefen einmal, ungefähr in dieser Reihenfolge: `klima2`, `land`, `inseln`, `krater`, `pegel` (Gelände und Wasser), `zonenbild`, `veg`, `barr` (Bilder),
`sandmeer1`–`5` (Steinmeer), `hafen21*`, `auf*`, `ost*`, `land1`–`4` (Häfen und Seewege), `watt`, zuletzt `fjord1`–`4` (Buchten im Süden).
