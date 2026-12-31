# Änderungen seit der Vorabfassung

Die Vorabfassung (5 Exemplare, Hardcover A5, WIRmachenDRUCK, Auftrag 755152) wurde am 10.12.2026 in Druck
gegeben: Inhalt `main-geschichten-druck.pdf` (252 Seiten), Umschlag `umschlag.pdf` (Stand von `main` nach
PR #125; Umschlag auf Wunsch der Druckerei mit 18 mm Rücken, `make umschlag RUECKEN=18`).

Hier steht jede Änderung danach, damit man sie in den gedruckten Exemplaren nachschlagen kann.
Neue Einträge oben. Seitenzahlen nach der Vorabfassung.

## 29.12.2026

- **Neues Buch „Atlas von Pentagonien“ angelegt** (Jan; nur Deutsch): `main-atlas.tex` mit `buch-atlas.tex`, Daten in `daten/atlas/de/`,
  Fließtext in `kapitel/atlas/de/`. Kapitel 1 der Mond als Ganzes, danach Westliche Hemisphäre, Östliche Hemisphäre, Ozeane und Steinmeer, jeweils mit einer
  Einleitung (Topologie, Klima und Vegetation, Bevölkerung und Wirtschaft) und den Kulissen: Steckbrief wie auf dem Globus, Wege,
  Reiseführertext, Geschichte (mit Initiale, darunter die Empfehlungen für die Weiterreise wie auf dem Globus). 14 der 60 Kulissen sind vollständig, bei den übrigen steht „noch offen“ (`python3 tools/atlas.py stand`).
  Atlas und Geschichten stehen während der Entwicklung zusammen und sind für zwei Bücher vorbereitet (Schalter `\ohnegeschichten`
  und `\nurgeschichten` in `main-atlas.tex`). `daten/atlas/de/` ist ab jetzt die maßgebliche Fassung der Texte.
  Die bestehenden Bücher ändern sich nicht.
- **Atlas: Sprichwörter über Ost und West** (Jan) im Abschnitt „Himmel“, weil es im Osten nachts nie ganz dunkel wird.
- **Atlas: Himmel in jeder Weltgegend** (Jan): Sonnenuntergang und Vollplanet auf dem Steinmeer, dazu Osten, Westen, Ozeane und Polargegenden;
  je ein Absatz „Himmel“ in den Kapiteln 2 bis 5, einer über die Pole in Kapitel 1. Nachgebessert: Zwielicht (Sonne und Vollplanet gleich hell, zwei Schatten),
  das Steinmeer als Spiegel nach dem Regen, der spiegelglatte Ozean nur als seltene Ausnahme.
  Globus: Schalter „Zwielicht“ zeigt die Zone, in der der Planet knapp über dem Horizont steht.
- **Atlas und Globus: Reisighütten (34) ist der größte Wallfahrtsort auf dem Steinmeer** (Jan), wegen Sonne und Vollplanet über dem nassen Stein:
  300 Einwohner (vorher 80), zweimal im Jahr 10.000 Pilger, Hütten auf Zeit, Zisternen und mitgebrachtes Wasser,
  dazu das neue Feuer am Morgen der längsten Finsternis (Jan; nach „Das Reisig“ im Orakel). Beschreibung und „Sehenswert“ neu.
- **Atlas und Globus: Reisighütten (34) und Aschegärten (17) liegen weiter westlich** (Jan), 34 mitten in der Zwielicht-Zone (Planet 12° statt 20° hoch), 17 bei 20°;
  Segelwege, Meilen und Fahrzeiten neu, weniger Kreuzungen (21 statt 25). Skript `globus/gelaende/skripte/zwielicht_oasen.py`.
- **Atlas und Globus: Lotsen in Stromland** (Jan): Kapitel Westen sowie 10 und 35 (Entwurf), Registereintrag.
- **Atlas und Globus: Strömungen im Kreiselmeer** (Jan): neue Absätze „Strömungen“ und „Mahlgänge“ (Entwurf), Schalter „Strömungen“ im Globus (`daten/atlas/de/stroemungen.yaml`).
  Seeweg und Handelsroute 14–33 gestrichen (jetzt 131 Wege, 18 Handelsrouten), 14–55 und 30–59 fahren außen um Pentanesien. Skript `globus/gelaende/skripte/kreiselmeer_wege.py`.
- **Globus und Atlas: Die Inseln stehen als Kraterrand um das Kreiselmeer** (Jan; vorher Meer der Mitte): Ziegeninsel und Drachenrücken als Sicheln, je fünf Pentaden und Inseln Pentanesiens;
  Kulissen und Seewege unverändert. Skript `globus/gelaende/skripte/kraterring.py`. Ebene „Meere“ ist wieder durchsichtig (Fehler aus PR #232).
- **Atlas und Globus: Geschichte der Wasserseite** (Jan): die versunkene Insel Dämmerland, der Krieg zwischen Licht und Schatten als Seekrieg, das Seereich im Dritten Äon,
  die Leute vom Meer, die Welle; Spuren in 3, 14, 16, 33, 49 und 59, Sage von 33 mit Glocken.
- **Atlas: Abschnitt „Geschichte“ in Kapitel 1** (Idee Jan, Entwurf): das Land unter dem Steinmeer, versunkene Reiche, der sagenhafte Krieg zwischen Licht und Schatten,
  fünf Äonen, die Zeit der Fürsten, früher mehr Einwohner als heute; Spuren in 2, 15, 30 und 47.
- **Atlas und Globus: Artefakte** (Jan) aus dem Ersten Äon: die Fünf (29), Große Mauer (45), Pyramiden (40), Königsgräber (12), Aquädukt (47), Stehende Steine (11), Haus ohne Tür (37).
- **Atlas: Zeitrechnung** (Jan): mehrere Kalender in „Kulte und Kalender“; Sagen von 11, 12, 29, 37, 40, 45 und 47 erzählen jetzt vom Ursprung der Artefakte; Burgen mit Äon oder Dynastie in 9, 19, 21, 41, 49, 50, 51, 54.
- **Atlas und Globus: Westlicher Ozean heißt Dunkler Ozean, Östlicher Ozean heißt Heller Ozean** (Jan). Globus: Schalter „Lichtseite“ und „Schattenseite“, dazu beide Hälften als Ansicht.
- **Atlas: vier Sorten Vulkane** (Kapitel 1): die Drachen flach und dünnflüssig, die Inselvulkane oft und klein, Raucher und Grantler steil und gefährlich,
  dazu ein Ring, dessen Berg nicht mehr da ist. In Palmoa (30) wird das Wasser wärmer.
- **Atlas und Globus: Kleine Ziegeninsel gestrichen** (Jan), samt ihrem Flachwasser; die Große Ziegeninsel heißt nur noch Ziegeninsel.
- **Atlas: Aussehen des großen Planeten** (Jan): ein Gasriese mit Streifen in fünf Farben und vielen Wirbeln; in Großstadt schaut man besser nicht hin.
- **Atlas und Globus: Inseln** (Jan): Schlangeninsel → Drachenrücken, Südostinseln → Frostinseln (Nördliche und Südliche Frostinsel), Große Ringinsel →
  Pentanesien, Kleine Ringinsel → Urlaubsinsel, Nordinseln → Streuselinseln. Dazu Natternkopf → Drachenkopf, Schlangenwald → Drachenwald; die Sage von
  Neue Siedlung erzählt jetzt von einem Drachen.
- **Atlas und Globus: weitere Namen** (Jan): Nördliche Sümpfe → Sumpfland, Westliche Steppe → Langweilige Steppe, Westliches Quellenland →
  Quellenland, Großer Kratersee → Meer des Vergessens, Kraterseefluss → Lethe,
  Kraterseewald → Wald des Vergessens, Steppenberge → Namenlose Einöde, Große Wüste → Sandwüste.
  Die Namenlose Einöde ist eine eigene Landschaft (vorher Westen von Drudien): die Steppe zu beiden Seiten der Schlucht des Klaren Flusses.
- **Globus: Der Drudische Wald** endet im Norden am Kulturland des Klaren Flusses (Jan; vorher mit dem gerodeten Land bis Großstadt), sein Name steht weiter südlich.
- **Globus: Alle Wälder** enden jetzt am Kulturland (Jan). Der Westwald ist durch die Rodungen am Trockenfluss in zwei Wälder zerfallen, Raunewald und Trockenwald.
- **Atlas: Raunewald** (Jan): neue Stelle bei Bauplatz, zum ersten Mal etwas Unheimliches.
- **Globus:** Teile mit demselben Namen zeigen den Namen statt der Nummer (Jan); W18 gehört zu W14, Stromwald.
- **Atlas und Globus: Transwüstien gibt es nicht mehr** (Jan): Der Süden gehört zur Sandwüste, die jetzt bis Meteoritenschmiede reicht, der Norden zum Nördlichen
  Urwald. Zwei Nebenflüsse im Norden der Wüste sind weg, Meteoritenschmiede hat statt des Flusses einen Brunnen. Kartenbilder und Karten neu
  (`globus/gelaende/skripte/sandwueste.py`). Die Östliche Steppe gibt es nicht mehr, der Rest gehört zu Südien.
- **Atlas und Globus: Nordwestien heißt Remozien, Südostien heißt Frostien** (Jan); dazu Bucht von Frostien, Frostwald (vorher Südostwald)
  und Fichtenwald (vorher Nordwestwald). Neuer Satz zu Remozien in Kapitel 2.
- **Atlas und Globus: Westien heißt Aridien** (Jan), und der Westienbarock Aridischer Barock. Neuer Satz zur Herkunft des Namens in Kapitel 2.
- **Globus: Namen auf der Karte** weichen den Kreisen der Orte aus (Jan).
- **Atlas und Globus: Nordostien heißt Mooria** (Jan), nach dem Moorfluss; dazu Golf von Mooria und Moorwald (vorher Nordostwald).
- **Atlas und Globus: Südwestien heißt Stromland** (Jan), dazu Bucht von Stromland und Stromwald (vorher Südwestwald und Südwald). Der Große Strom ist jetzt
  der breiteste Fluss des Mondes, bei Strombrück und Torfstich rund eine Meile (vorher zwei Drittel und drei Viertel, so breit wie der Kalte Fluss).
- **Atlas: Strombrück ist eine Stadt auf Inseln** (Jan): keine Brücke mehr über den Großen Strom, denn er ist dort zu breit und auf dem anderen Ufer ist nichts.
  Einundsechzig feste und schwimmende Inseln mit kleinen Brücken dazwischen. Alle Texte zu 10, die Sage, Wasser, Handel, Tafel der Jahreszeiten und
  Kapitel 2 angepasst. Bei Torfstich ist die Schiffbrücke jetzt die einzige Brücke weit und breit.
- **Atlas und Globus: neue Namen für 14 Orte und 8 Flüsse** (Jan; zu viele auf -hafen, -haven und -stadt): 3 Westhaven → Rabenhagen, 6 Weidenhafen →
  Weidenau, 9 Deichstadt → Trockenmünde, 10 Brückenstadt → Strombrück, 16 Holzhafen → Ringhall, 30 Palmenhafen → Palmoa, 31 Lagunenstadt → Kohlmarkt,
  41 Mühlenstadt → Mühlheim, 44 Werftstadt → Lindenweiler, 49 Drudhaven → Floria, 50 Auswandererhafen → Fernsund, 55 Neustadt → Neuenstein,
  56 Siedlerhafen → Kolonia, 59 Ziegelstadt → Ziegelhausen. Flüsse: Nordfluss → Fichtenstrom, Ostfluss → Schneller Fluss, Nördlicher / Mittlerer / Südlicher Westfluss →
  Laubfluss / Dornfluss / Heckenfluss, Südwaldfluss → Stiller Fluss, Nördlicher / Südlicher Küstenfluss → Kakaofluss / Honigfluss. Karten neu gezeichnet.
- **Atlas und Globus: Schnee, Temperatur, Pässe** (Jan): Auf dem Globus gibt es die Karte „Temperatur“, die Schalter „Schnee und Packeis“
  und „Pässe“ und einen Schieber für den Monat. Gerechnet mit `globus/gelaende/jahreszeiten.py`, angeglichen an die Steckbriefe. Fast alle Pässe sind das
  ganze Jahr offen; zu sind zeitweise 38–43, 38–40, 34–43 und 26–27. Neu in Kapitel 1: Absatz über Schnee und Eis, Tafel „Wege, die zuschneien“;
  je ein Satz bei 26, 34, 38, 40 und 43.
- **Atlas: Regen, Sonnenwenden, Eis** (Jan): Der Regen auf dem Steinmeer verdunstet zu zwei Dritteln, der Rest fließt durch Fugen und Risse in
  die Ströme darunter. Sonnenwendfeste in Winterhafen, Brückendorf, Badehaus, Torfstich und Kräuterhaus. Beim Eisbruch schaut man nur
  noch von festem Boden aus zu; in Brückenstadt heiratet man erst nach dem Eisgang.
- **Atlas: Feste nach der Jahreszeit** (Jan): zweite Tafel in „Kulte und Kalender“ (Eisbruch, Schmelzwasser, Regen, Eisgang, Blüte, Hochwasser),
  Zeiten aus dem Klima- und Flussmodell (`globus/gelaende/skripte/pegel2.py`). Wasserstände von Kautschukmarkt, Flussschwinde,
  Köhlerlichtung und Wassersturz im Jahreslauf ergänzt.
- **Atlas: Tabellenköpfe** (Jan): Bei der Tafel der Waren stand der Kopf zweimal auf der Seite; behoben für alle Tafeln.
- **Atlas: Sehenswert bei allen Orten** (Jan): Auch die 29 kleinen Kulissen haben jetzt einen Absatz „Sehenswert“, meist über das, wonach der
  Ort heißt (Große Sternwarte, Jagdhaus, vier Wirtshäuser, die sich für das erste halten, Reste der ersten Härterei).
- **Atlas: Sakralbauten** (Jan): neue Stelle in Kapitel 1 über verschiedene Religionen, Pilger, Orden und Klöster; zwei freche Stellen
  gestrichen. Zehn große Sakralbauten haben Reliquien oder Bräuche bekommen, Orden gibt es in Sternwarte, Gehöft und Kräuterhaus.
- **Atlas: der große Planet steht über der Ostküste** (Jan; vorher über der Mitte des Steinmeers), fast senkrecht über Großstadt. Drudien hat
  helle Nächte, Westien dunkle, auf dem Steinmeer steht er niedrig im Osten. Neu: Phasen im Lauf eines Tages, Polarlichter, Abendstern mit
  Fünfstern alle acht Jahre. Geändert: Abschnitt „Himmel“, Klima, Steckbriefe aller Orte, 36 Ortstexte.
- **Atlas: Abschnitt „Kulte und Kalender“** (Jan): Finsternisse (zweimal im Jahr drei Wochen, zugleich mit der Flaute), Durchgang, Großes
  Jahr, Tafel der Feste und Wallfahrten, Rat zur Unterkunft. Drei Gebirgswege sind Pilgerwege: 12–54, 26–27 und die Wege um 43.
- **Atlas: Gaben an den Strom** (Jan): Flussschwinde, Köhlerlichtung und Wassersturz hängen als Pilgerorte zusammen.
- **Atlas: Reiseführertexte für alle 60 Kulissen** (Jan: erst die Beschreibungen, die Geschichten ruhen vorerst): 46 neue Texte in
  `daten/atlas/de/reisefuehrer.yaml`. `tools/reise.py` setzt jetzt den Dativ („in fünf Tagen“); Gruppen ohne Karte beginnen nicht mehr
  mit einer fast leeren Seite.
- **Atlas: Sehenswürdigkeiten und fünf Universitäten** (Jan): Jede der 31 Städte hat einen Absatz „Sehenswert“ (`sehenswert` in
  `reisefuehrer.yaml`), dazu in Kapitel 1 „Baukunst und Universitäten“. Regel: Grundriss immer ein Fünfstern; das erste Element des
  Tripels gibt den Baustoff (Holz; gebrannte Ziegel, Lava; Lehm, Fels; Kupfer, Eisen; Boote, Stelzen, Treibholz), die Wendung das
  Verhalten und die Form: spitze Dreiecke (II, VI, VII, IX, XI, XII) hoch und spitz, stumpfe (I, III, IV, V, VIII, X) flach und rund.
- **Globus: Tunnel** (Jan): Der Tunnel zwischen Kupferhütte und Flussschwinde ist jetzt eingezeichnet (vorher eine gewöhnliche Straße);
  im Text von 46 steht, dass er nach Osten führt. Die Serpentinen dort gehören zum Passweg nach Norden, nach Bauplatz.
- **Atlas: Speicherstadt** (Jan): Auslaufen kann man nur einmal am Tag bei Flut, und der Leuchtturm brennt in drei Farben.
- **Atlas: Kautschukmarkt** (Jan): Die letzte Anlegestelle für Kanus liegt oberhalb des Wasserfalls. Das Stadion ist
  eine natürliche Mulde am Rand des Steinmeers, kein Bauwerk.
- **Atlas: Steinmeer** (Jan): In Köhlerlichtung treffen sich Großer Strom und Quellenfluss, dort ist der Stein eingestürzt. Höhe und Gefälle
  stehen im Kapitel. Die fünf Drachenvulkane haben Höhen, Tiamat ist mit 16.800 Fuß der höchste Berg des Mondes (vorher Kahlkopf).
  Der Grund von Gehöft liegt hundert Fuß unter dem Stein. Vom Hof bis zum Wall sind es fast fünfzig Meilen, der Segelwagen
  fährt durch (kein Umsteigen am Tor). Ebenso bei Reisighütten und Aschegärten.
- **Atlas: Köhlerlichtung** (Jan): Der Strom fließt von Norden nach Süden durch die Spalte, eine Brücke gibt es nicht, zu den Segelwagen
  reitet man ein bis zwei Tage. Höhe berichtigt (600 statt 1.185 m, sonst läge der Grund der Spalte höher als das Steinmeer).
- **Atlas: Wassersturz** (Jan): Die Stadt liegt am östlichen Ende des Wasserfalls, gewohnt wird in der Felswand an den Kehren, und die
  Mauer zur Kante ist die mit den bronzenen Ringen.
- **Atlas: Großstadt** (Jan): vier Flussarme, zwei Ufer und drei Inseln, also fünf Stadtteile; Vorstädte vor der fünften Mauer.
- **Atlas: Reihenfolge der Beschreibungen** (Jan): Steckbrief, Beschreibung (mit Sehenswert, Baukunst, Kultur und Sport), Sage,
  Verkehrsanbindung, Wegetafel; auf dem Globus steht die Sage ebenso vor der Verkehrsanbindung. Der Rahmen der Sage darf jetzt über
  die Seite brechen, die Spalten der Wegetafel sind neu verteilt.
- **Atlas: Namen ohne Artikel** (Jan): Alle Kulissen heißen wie Orte, die nach dem Haus benannt sind: Kupferhütte, Jagdhaus, Letzter
  Acker (vorher Die Kupferhütte …). Im Text „nach Kupferhütte“, „in Badehaus“; mit Artikel nur noch, wo das Gebäude selbst gemeint
  ist. Gilt für Reiseführer, Sagen, Kapitel, Register, Tafeln, Wegenotizen und Globus.
- **Atlas: Ursprungssagen** (Jan): zu jeder der 60 Kulissen eine, zwei Absätze, im Rahmen am Ende der Beschreibung und auf dem Globus
  (`daten/atlas/de/sagen.yaml`); angelehnt an die Geschichten mit derselben Nummer in der Fantasy-Ausgabe. Gestalt: `\sagenart` in
  `main-atlas.tex` (Rahmen, eigene Seite, eigene Schrift, ohne). Die vierzehn langen Geschichten sind jetzt ausgeschaltet
  (`\mitgeschichten`), bleiben aber erhalten.
- **Atlas: Kultur und Sport** (Jan): Opernhäuser (60, 9), Theater (50), Konzerthaus (44), Stadien und Sportarten (8, 32, 39, 10, 51),
  Prachtstraße (60), fünfeckiger Triumphbogen (41), Obelisk (7), Planstadt (56), älteste Siedlung (2), alter Grundriss (49);
  neuer Absatz `kultur` in `reisefuehrer.yaml`, in Kapitel 1 der Abschnitt „Bühne und Sport“.
- **Atlas: Schalter für die Geschichten** (Jan): `\def\mitgeschichten{1}` in `main-atlas.tex` wie in `main.tex`; auskommentiert entsteht
  der Atlas ohne Geschichten. `make atlas-ohne` und `make atlas-geschichten` gehen weiter wie bisher.
- **Atlas: Querverweise und Register** (Jan): Namen anderer Orte sind anklickbar (am Bildschirm blau, in der Druckfassung schwarz);
  Seitenzahlen in den Wegetafeln, bei den größten Orten und unter „Weiter“; hinten ein Register mit Namen, Speisen, Tieren, Waren,
  Bauwerken und Bräuchen. Sachbegriffe stehen in `daten/atlas/de/register.yaml`, die Marken setzt `tools/atlas_register.py`, die Seiten
  holt sich LaTeX selbst (drei Läufe, kein Zwischenprogramm). Die Einleitungen liegen darum fertig in `build/atlas/de/kapitel/`;
  geändert werden sie weiter in `kapitel/atlas/de/`, danach `python3 tools/atlas.py`.
- **Atlas: Fünfersystem** (Jan): Jahrfünfte und die Stockwerke von Ziegelstadt sind im Fünfersystem notiert (3443 = 498), also ohne die
  Ziffern 5 bis 9; alle Angaben in Reiseführer, Kapitel 1 und Geschichte 59 angepasst, `tools/atlas.py` prüft es.
- **Atlas: Wirtschaft und Verkehr** (Jan): neue Abschnitte in Kapitel 1 nach „Länder und Leute“: Stand der Technik, keine Kohle und kein
  Erdöl, Eisen selten, dafür Naturalien und Obsidian wertvoll; Segeln, Flussfahrt, Reiten, Segelwagen („Reisen“ heißt jetzt „Verkehr“).
  Dazu passend Eisen in den Ortstexten 21, 32, 51, 54 durch Bronze oder Metall ersetzt; 17 liefert auch Obsidian.
- **Atlas: Verkehrsanbindung** (Jan): Der Reiseteil jeder Beschreibung hat diese Überschrift, im Buch und auf dem Globus.
- **Atlas: Zuordnung** (Jan): Der größte Ort jedes Küstenlandes (6, 9, 35, 31, 60, 50) steht bei seiner Landschaft an erster Stelle,
  die übrigen Häfen bei den Ozeanen; dort Verweise mit Seitenzahl (`verweise` in `raeume.yaml`).
- **Atlas: Baukunst** (Jan): 35 Orte, darunter alle Städte, haben einen Absatz über Stadtmauer, Burg oder Palast und Sakralbau, Häfen
  dazu Leuchtturm oder Mole (`baukunst` in `reisefuehrer.yaml`); in Kapitel 1 die Zählung nach Jahrfünften und eine kleine Stilkunde.
- **Atlas: „Hafenstadt in Westien“ heißt Westhaven, „Hafenstadt in Drudien“ heißt Drudhaven** (Jan).
- **Quellen des Globus ins Repository gelegt** (Jan): `globus/` mit Programm, Texturen, Geländemodell und Arbeitsskripten, dazu
  `daten/atlas/de/grundlage/`. `make globus` baut `daten.json` und `namen.json` aus denselben Daten wie der Atlas; geprüft: bitgleich
  mit dem Artefakt vom 29.12.2026.

## 24.12.2026

- **Nach der gedruckten Vorabfassung** (Jan; PR #204, de und en):
  - **Kopfzeile tiefer**, in beiden Büchern: Die Farbfelder („Holz“ …) saßen nur 1,2 mm unter der Schnittkante und wurden angeschnitten;
    jetzt 6 mm (Geschichten 7,8 statt 3,6 mm). Der Satzspiegel bleibt, kein Umbruch ändert sich.
  - **Die 20 Paare:** Die Reihen der sechs Tripel ragten über den Satzspiegel (S. 94: bis in den Bund), und die ersten beiden klebten
    aneinander. Jetzt gleichmäßig verteilt auf Satzbreite (`tools/buch.py`).
  - **„Die Pfade“ und „Die Mathematik des Pentagame“ nicht mehr im Orakelbuch**, sie sind für ein eigenes Buch vorgesehen. Die Dateien
    bleiben; zum Ansehen `xelatex "\def\mitmathematik{1}\input{main}"`. Die Verweise in „Die Elemente im Pentagame“ und Felix Klein in
    den Quellen entfallen.

## 22.12.2026

- **Orakelbuch: Doppelungen und Widersprüche bereinigt** (Jan; PR #203, de und en; nur erklärende Texte, keine Sprüche):
  - „Anhang: Wege durch die Geschichten“ gestrichen (stand nur im Orakel mit Geschichten, dort hinten); er wiederholte „Die Pfade“.
    Übernommen: jede Geschichte hat genau zwei Vorgänger („Was geschah zuvor?“).
  - „Die Pfade“: im Buch mit Geschichten stimmt jetzt, wo die Empfehlungen stehen; „In der ersten Runde … zweimal …, in der zweiten
    nur einmal“ statt „2 und 1 Mal“ (Zahlwörter aus `tools/fortsetzung.py`); Verweis auf den mathematischen Anhang entfällt.
  - „Die 20 Paare“: die Reihe aus dem *Suwen* steht nur noch bei den Elementen; „Gegenstück, das Inverse“.
  - „Gefühle im Wandel“: „Die Sätze zum Gemüt folgen … erst Gleichgewicht, dann Übermaß“ statt „Die Sprüche … erst Licht, dann Schatten“.
  - Einführung, „Im Spiel“: Der weiße Hase zieht über die rote und die gelbe **Ecke** (statt Kreuzung) zur weißen Ecke hinaus.
  - „Die 60 Tripel“: neuer Absatz „Nachbarn und Inverses“ mit Verweis auf „Die Nachbarn“; dafür
    entfällt im Absatz „Wendungen“ der Halbsatz, der den ersten Absatz wiederholte.

- **Inhaltsverzeichnis des Orakelbuchs: Titel fluchten** (Jan; PR #200, de und en, auch mit Geschichten): Buchstaben, Zahlen und
  Schritte (+1, −2) stehen rechtsbündig in einem gleich breiten Kasten wie in der Fantasy-Ausgabe (`\tocnr` in `tex/praeambel.tex`,
  Breite = VIII). Kein Text geändert, Umfang unverändert.

- **„Die Nachbarn“: Der Würfel ist nur ein Schnitt** (PR #199, de und en): neuer Absatz am Ende von „Der gläserne Würfel“ (Jans Beobachtung).
  Weil alle drei Achsen im Kreis laufen, ist das Haus der Tripel ein dreidimensionaler Torus, der Würfel nur dessen Aufschnitt zwischen
  Wasser und Holz; dreimal geradeaus führt zurück (13 → 58 → 7 → 13). Nicht in der Vorabfassung.

- **Begegnung M (Abt–Bäuerin, „Der feste Grund“) ganz neu** (Jan; PR #201, de und en; S. 95): Statt des verweigerten Nachtlagers an der
  Klosterpforte bringt die Bäuerin junge Eichen für den lehmigen Hang unter dem Kloster. Der Abt lässt ihn nicht umpflügen; gemeinsam
  setzen sie die Bäumchen einzeln in den festen Boden, und Jahre später hält der Hang im Sturm jede Eiche. Grund: Die alte Geschichte
  hatte mit dem Spruch nichts zu tun, und das Kloster liegt nicht am Heimweg der Bäuerin. `welt.md` ergänzt. Danach von Jan
  verbessert („rumpelte er“, „schickte er nach der Spitzhacke“, „beim Meierhof“); en nachgezogen (PR #202).

- **Bild „Keller-Bibliothek“ abgelegt** (PR #198): `skizzen/keller-bibliothek.png` (2116 × 1634 Pixel) zur späteren Verwendung, nirgends
  eingebunden. Schnitt durch einen unterirdischen Bau nach dem Würfel aus „Die Nachbarn“, Vorderseite (Ende = Wasser): beleuchtete
  Kammern = Tripel, zugemauerte Nischen = leere Felder, rechts der Schacht; in Kammer 41 ein Geheimgang hinter dem Bücherregal.
  Mit Gemini gezeichnet, danach von Hand nach dem Würfel berichtigt.

- **Fantasy-Ausgabe: Farben in Worten** (Jan nach dem Probedruck; PR #197, de und en): Im Schwarzweißdruck fehlte jeder Hinweis,
  welche Figur welche Farbe hat. Die fünf Biographien enden jetzt mit „Ihre Farbe ist **Grün**“ usw. (auch im Orakel mit
  Geschichten; `portraets.yaml` kennt dafür `**fett**`). Das Verzeichnis nach Figuren ist einspaltig und nennt neben den Schilden die
  Farben („rot weiß gelb – 20 – Die Pflugschar“), ohne Unterführungszeichen, drei statt zwei Seiten (weiterhin 128 Seiten). Kleine
  Schilde: Rand beim Ritter und beim Abt dunkler.

- **Korrekturen nach dem Probedruck der Fantasy-Ausgabe** (PR #197, de und en): Auf den Titelseiten der sechs Bücher stand der
  Rahmen 5 mm weiter außen als Titel und Brett; jetzt mittig um beide (`xshift` in `\buchrahmen`, nur Druckfassung). Umschlag: Karte
  und Spruchband 5 mm vom Rücken weggerückt, weil der Falz dort rund 8 mm wegnimmt, Karte 128 statt 136 mm breit; Rückseite
  spiegelbildlich. Klappentext mit deutscher Silbentrennung (gedruckt: „Dor-fkrug“, „vielle-icht“). Nicht in der Vorabfassung,
  betrifft nur den Probedruck 755152-10.

- **„Die Pfade“: neuer Schlussabsatz** (Jan, Overleaf; en PR #196): „Und schließlich gibt es immer noch die Möglichkeit …“ am Ende von „Der Weg der Zuschauer“. Englisch nachgezogen, ebenso eine Kleinigkeit im Anhang („As early as 1884“). Englisch damit auf dem Stand des Deutschen.

- **Nachbarn, Inverses und drei neue Kapitel** (PR #194): Unter jedem Tripel stehen jetzt „Die Nachbarn: …“ (die sechs Tripel, die sich in genau einem Element unterscheiden; Reihenfolge Anfang −/+, Mitte −/+, Ende −/+) und „Das Inverse: …“ (rückwärts gelesen); das Inverse auch unter allen Paaren, Wendungen und Richtungen. Berechnet in `tools/buch.py`; die drei Fußzeilen der Tripel stehen kleiner und am Seitenfuß, keine Seite läuft über. Neues Kapitel **„Die Nachbarn“** nach den Tripeln: das Achsenkreuz (Tripel = Kette abc, + im Uhrzeigersinn, − dagegen), dann das Haus der 60 Tripel als massiver, gläserner und in Stockwerke zerlegter Würfel, immer mit Tripel 13 (`tex/haus.tex`). Neues Kapitel **„Die Pfade“**: „Wege durch die Geschichten“ für das Orakelbuch, im Haus neu gelesen, dazu ein Rundgang von Nachbar zu Nachbar. Davor neues Kapitel **„Von den Sprüchen zu den Geschichten“**: wie die „Geschichten aus Pentagonien“ entstanden sind, mit dem Entstehungsschema aus `skizzen/` (`tex/schema.tex`) und Tripel 13 als Beispiel. Alle Aussagen und den Rundgang rechnet `tools/nachbarn.py` nach. De und en. Keine Sprüche geändert.

## 21.12.2026

- **Labyrinth: neues Labyrinth (Seed 9350)** (PR #193): Der Weg führt erst nach einer ganzen Runde zum Ziel; im alten Labyrinth sah man es vom Raum davor schon direkt. Neue Einstellung `--inner-gap` (Rauten am Stern in den ersten vier Fünfteln nur als Seitenzweige), steht in der Maske; alte Masken bleiben gültig. Gleiche Geschichtenfolge am Weg (de 49 … 54, en 52 … 15), nur die Zahlen in den Räumen neu; Zahlen 9,6 pt. Abbruch mit Fehler, wenn eine Zahl nicht passt. Nicht im Buch.

- **Labyrinth: Eingang oben, Geschichten am Weg in lesbarer Folge** (PR #192): Zeichnung um 180° gedreht (Eingang oben, wie die Tore von Druweiler). Die 27 Zahlen am Weg sind Nummern von Geschichten; neues `labyrinth/lesefolge.py` wählt sie so, dass sie sich der Reihe nach lesen (wer zuletzt gehandelt hat, beginnt; Jahreszeiten wie bei Weg II): de 49 Die Blüte … 54 Der Brunnen mit 6 statt 22 Brüchen, en 52 Die Probe … 15 Der Meiler mit 7 Brüchen. Masken neu, Labyrinth und Sprüche unverändert. Nicht im Buch.

- **Labyrinth auf der Penrose-Parkettierung** (PR #191): neuer Ordner `labyrinth/` mit Generator (`penrose_maze.py`), Masken für de und en und den erzeugten TikZ-Dateien und PDFs (110 mm breit, A5; Seite 1 Labyrinth, Seite 2 Lösung). Die 27 Zahlen am Lösungsweg ergeben über die Buchstabenlisten „Der Weise sieht drinnen die Welt“ / „The wise knows the world indoors“ (Laozi, Daodejing 47). Noch nicht ins Buch eingebunden; sonst nichts geändert.

## 17.12.2026

- **„Die Elemente im Pentagame“ ausgebaut, Anhang „Die Mathematik des Pentagame“** (PR #189): neue Abschnitte „Das alte Bild und seine Grenze“, „Was das Pentagame hinzufügt“, „Heimkehr“, „Außen und innen“ (Himmelsstämme, 五合) mit neuem Bild (`\brettstaemme`); im Kapitel „Die zwölf Wendungen“ Absatz „Dreiecke auf dem Brett“; im Kapitel über die Elemente ein Satz zu den zwei Formen jedes Elements; neuer Anhang nach dem Nachwort (`kapitel/de/mathematik.tex`); Quellen: Klein 1884. `amsmath` geladen. Keine Sprüche geändert.

- **Wendungen: beide Tafeln nebeneinander** (PR #188): Die Übersicht mit den Schaubildern der Wendungen im Pentagame (bisher eigenes Kapitel „Übersicht der Wendungen“ nach den Tripeln, `register.tex`) steht jetzt im Kapitel „Die zwölf Wendungen“ auf der rechten Seite neben der Namenstafel (links; S. 70/71 im Orakelbuch ohne Geschichten); neue Bildzeile „Dieselbe Tafel mit den Schaubildern …“. Das Kapitel „Übersicht der Wendungen“ entfällt. `main-en.tex`: Schalter `\mitgeschichten` wie im Deutschen standardmäßig aus.

## 16.12.2026

- **Graustufen-Druckdatei verlustfrei** (PR #186): `make fantasy-druck` speichert die Bilder (Karte, Stein, Buch-Vignetten) nach der Umwandlung in Graustufen jetzt verlustfrei (Flate) statt als JPEG. Auflösung unverändert (399 bzw. 877 ppi); Datei ca. 6 MB statt 1,7 MB. Kein Text geändert.

- **Wieder Weg II, Heraklit neu verteilt** (PR #185): Gedruckt wird wieder Weg II (nach Jahreszeiten,
  `GEDRUCKTER_WEG = 'II'`); die Initialen sind entlang seiner fetten Empfehlung ab Geschichte 1 neu gesetzt, de und en
  („Der Weg hinauf und hinab …“ / „The way up and the way down …“). Dafür beginnen 54 Geschichten (de) bzw. 53 (en) anders,
  meist nur umgestellt. Druckdateien neu (Graustufen, 128 Seiten).
- **15 Der Meiler** (S. 143): Der Meiler ist der des Schmieds, die Chorbrüder haben ihn im Klosterwald aufgeschichtet, der Abt
  wacht wegen der Brandgefahr mit; er bekommt einen Anteil und gibt der Bäuerin davon („Circa fünf Lagen Buchenholz …“, Jan).
- **„Weiter: Lies …“** (PR #184): statt „Wie geht es weiter? Lies …“ unter allen Geschichten (Fantasy-Ausgabe und Orakel mit
  Geschichten), im Anhang und in der Leseanleitung; en „Next: read …“ statt „What happens next? Read …“.
- **„Zurück: Lies …“** (PR #184, Orakel mit Geschichten): unter den Begegnungen statt „Zurück zu Abt, Ritter und Müllerin: Lies …“;
  en „Back: read …“.
- **Druckdateien in Graustufen** (PR #184): Der Probedruck ist 1/1-farbig bestellt; `make fantasy-druck` wandelt den Innenteil
  mit Ghostscript in Graustufen (Initialen, rote Buchstaben, Bretter, Karte, Stein). Geprüft: keine Farbe auf allen 128 Seiten.
- **Tripel 22** (S. 157): Gemüt „Glaube schenkt auch in bangen Zeiten Hoffnung.“ (ohne „neue“), damit die Seite nicht
  überläuft; en „Faith brings hope even in anxious times.“
## 15.12.2026

- **Gedruckt wird wieder Weg I** (PR #183, für den Probedruck): Die Fortsetzungen unter den Geschichten folgen Weg I (c-d-e /
  c-e-d), denn auf ihm ergeben die Initialen den Heraklit-Satz (de und en). Weg II (nach Jahreszeiten) bleibt in
  `fortsetzung.yaml`; Schalter `GEDRUCKTER_WEG` in `tools/fantasy.py`. Dazu Jans Overleaf-Änderungen ins Englische: 44 Pappel
  statt Eiche, 56 „einverstanden“, „legte das Feuer“; „Die fünf Bücher“: „Er glüht förmlich für die Geschichte“, „süßer
  Sommerwein“; „Des Rätsels Lösung“ ohne Spendenaufruf. Druckdateien neu.
- **Fehler im Heraklit-Rätsel gefunden** (PR #182): Die Initialen folgen Weg I, gedruckt wird aber Weg II (erste Empfehlung). Auf
  dem gedruckten fetten Weg ergeben sie darum nichts. `tools/fantasy.py` prüft jetzt den gedruckten Weg und warnt. Korrektur folgt.
- **Umschlag Rücken 12 mm** (PR #181): nach der Druckdatenprüfung von WIRmachenDRUCK (Auftrag 755152-10) Doppelseite 348 × 245 mm
  (12 mm Rücken, 15 mm Beschnitt); `FRUECKEN = 12`.
- **Fantasy-Ausgabe zum Probedruck** (PR #179): Umschlag `umschlag-fantasy.tex` (Hardcover A5, wie das Orakel): vorn die Karte
  mit dem Titel auf einem Spruchband wie bei den Wappen, oberhalb der Mühle, Rücken so groß wie möglich, hinten Klappentext und der
  Rätselstein; de und en. `make fantasy-druck` baut Innenteil (zweiseitig, 8 mm Bindekorrektur, DIV 14, 3 mm Beschnitt,
  128 Seiten) und Umschläge; Rücken laut Druckerei 15 mm (Kompakt-Buch, 60 g/m² Werkdruck mit 2,0-fachem Volumen; `FRUECKEN`); die Karte ganz mit ihrem
  Rand auf dem Deckel, mittig unter dem Spruchband;
  das Spruchband nach oben gewölbt, auf der Karte über den Bergen; vorn kein Autorname. Die Rahmen der Titelseiten stehen im Druck um die halbe
  Bindekorrektur nach außen.
- **Druckfassung zweiseitig** (Fantasy-Ausgabe): Kopfzeile innen die Schilde, außen das Buch, damit das Buch auch auf den
  linken Seiten steht.
- **Ungerade Seiten** (nur Fantasy-Ausgabe): die fünf Bücher, das Buch der Begegnungen und „Vom Ursprung des Pentagame“ beginnen
  auf einer ungeraden Seite, nötigenfalls nach einer leeren Seite.
- **Kopfzeile** (nur Fantasy-Ausgabe): links die Schilde, rechts statt Nummer und Titel der Name des Buchs („Das Blaue Buch“,
  „Das Buch der Begegnungen“).
- **Buch der Begegnungen** (Titelseite): Untertitel nur noch „aus dem Dorfkrug“ / „from the village tavern“, wie bei den anderen Büchern.
- **Titelseiten der Bücher** (PR #175, nur Fantasy-Ausgabe): wie der Einband der kleinen Bücher, jedes Buch mit eigenem
  Rahmen und einem Anklang an sein Element: Grün Ranken (`pgfornament`), Rot eiserne Beschläge mit Nieten und Schließe,
  Gelb Buchdeckel mit Kartusche und Knoten (`celtic`), Weiß eine Kette, Blau ein Wellenband, Begegnungen ein Flechtband.
  Darin Titel, Herkunft und das Brett mit der Ecke des Hofes in Schwarz, bei den Begegnungen dasselbe Brett ganz weiß.
  Ohne Seitenzahl.
- **Rätseltafel** (PR #174, nur Fantasy-Ausgabe): letzte Seite, unkommentiert: 60 leere Kästchen in fünf Zeilen nach Wörtern,
  für die Initialen auf dem fetten Weg; darunter die Schlussvignette. Erzeugt von `tools/fantasy.py`, das den Satz gegen die
  Initialen prüft. Im Deutschen steht die Tafel auf einem behauenen Stein im Stil der Karte (`bilder/raetselstein-de.png`, Jan mit Gemini,
  hochgerechnet); im Englischen ebenso mit der englischen Anordnung (`bilder/raetselstein-en.png`).
- **56 kürzer** (S. 225, PR #173): „an den Obstgärten vorbei“ gestrichen, damit die Geschichte auf ihrer Seite bleibt. de und en.
- **Karte dichter** (PR #172): Jans neue Fassung der Winterkarte (Wege begradigt, mit Gemini mehr Bäume, verschneite Büsche
  und Felsen, keine leeren Flächen mehr), wie zuvor auf 1726 × 2304 Pixel hochgerechnet; in beiden Büchern (S. 62).
- **Schlussvignette** (PR #171, nur Fantasy-Ausgabe): fünf Pentagramme im Kreis, klein – mittel – groß – mittel – klein, statt eines.
- **Rote Buchstaben** (PR #170, nur Fantasy-Ausgabe): Die Buchstaben der Begegnungen (A–U) stehen in Rot, in Überschrift, Kopf,
  Inhaltsverzeichnis, Verweisen, Porträtseiten und Verzeichnis nach Figuren; die Nummern der Geschichten bleiben schwarz.
- **en nachgezogen** (PR #169): Jans Änderungen aus „Amendmends“ (59: die schönsten Krüge „auf seinem Hof“; Schluss von „Die fünf
  Bücher“: Abstecher ins Buch der Begegnungen, „nicht so leicht, sich nicht zu verlaufen“).
- **Heraklit in den Initialen** (PR #169): Wer der fetten Empfehlung ab Geschichte 1 folgt, liest in den Initialen „Der Weg
  hinauf und hinab ist ein und derselbe; was du suchst, bist du selbst“ (Heraklit, Diels B 60, und ein Nachsatz; genau
  60 Buchstaben). Dafür beginnen 57 Geschichten anders, meist nur umgestellt (S. 113+2n); in 7 der Hammer ausdrücklich,
  in 10 „um diese Zeit“ statt „im Herbst“. en ebenso, mit eigenem Satz: „The way up and the way down are one and the same;
  what you seek is in yourself“ (60 Buchstaben, derselbe Weg).
- **Wege durch das Buch der Begegnungen** (PR #168, nur Fantasy-Ausgabe): unter jeder Begegnung zuerst „**Weiter im Buch
  der Begegnungen: Lies X** oder Y.“ (wer geantwortet hat, beginnt die nächste), darunter „Zurück: Grünes Buch 1 oder 2,
  Rotes 12 oder 21 …“ statt „Zurück zu …: Lies …“. Kleiner Zyklus AEINR BSOKF CLTGP DQHUM (vier Runden: geben, nehmen,
  verlangen, widersetzen), großer gemischter Zyklus FAHR DOM CK GNU IPB TEL SQ; beide in `daten/fantasy/fortsetzung.yaml`.
  en: Titelei „carefully checked“ nach Jans Overleaf-Änderung.
- **Erzähler statt Anleitung** (PR #167): Jans neuer Schluss von „Die fünf Bücher“ (Fantasy-Ausgabe S. 12), korrigiert
  („zur Hand“, „von zu Hause aus“, „beginnt auf einem der fünf Höfe“, die beiden Empfehlungen genau), ersetzt in der
  Fantasy-Ausgabe die Einleitung von „Die fünf Helden“ (fuenf.tex) und „Wie man die Geschichten liest“ (lesen-allein.tex);
  das Kapitel „Die fünf Helden“ beginnt nun gleich mit Bertas Porträt. Im Orakel mit Geschichten bleibt beides. en: der
  Absatz übersetzt, und das Buch der Begegnungen steht wie im Deutschen vor dem Ritt zum Meierhof; Jans Overleaf-Änderungen nachgezogen
  (Schmiede: „Wachs in die Ohren“; Rittergut: „mit geradezu eiserner Disziplin“).
- **Mitten, Blaues Buch** (PR #166): de und en. 50 (S. 213) „ging am Bach entlang hinüber zum Abt“; 51 (S. 215) „quer
  übers Tal herübergeritten“; 53 (S. 219) „oben am Dorf vorbei“; 54 (S. 221) „vom Dorf den Weg herauf“; 55 (S. 223) „über
  den Bach herauf“; 56 (S. 225) „ging an den Obstgärten vorbei hinunter zur Schmiede“; 57 (S. 227) „ging hinunter zum
  Schmied“, „ging unten am Dorf vorbei hinauf zum Ritter“; 58 (S. 229) „kam durch den Wald herauf“; 59 (S. 231) „stieg zur
  Mühle hinauf“; 60 (S. 233) „kam durch den Wald herunter“, „kam am Bach entlang herüber“.
- **Mitten, Weißes Buch** (PR #166): de und en. 38 (S. 189) „trug die Klinge hinab und über den Bach zum Schmied“;
  39 (S. 191) „und stieg durch den Wald zur Mühle hinauf“; 41 (S. 195) „stieg er hinauf zur Müllerin“; 42 (S. 197) „vom
  Meierhof herübergelaufen“; 43 (S. 199) „ritt er quer übers Tal zur Bäuerin“; 44 (S. 201) „kam oben am Dorf vorbei
  herüber“; 45 (S. 203) „ritt der Ritter hinüber zum Meierhof“, „ging die Bäuerin flussabwärts zum Abt“; 46 (S. 205) neuer
  Satz „Er brachte sie unten am Dorf vorbei hinab in die Schmiede.“; 47 (S. 207) „kam über den Bach herab“.
- **Mitten, Gelbes Buch** (PR #166): de und en. 26 (S. 165) „ritt quer übers Tal hinüber“; 27 (S. 167) „Der Schmied kam
  zum Gut herauf, und sie brachen auf.“; 29 (S. 171) „lief unten am Dorf vorbei zum Gut hinauf“; 30 (S. 173) „durch den
  verschneiten Wald herunter“; 31 (S. 175) der Garten „oben am Hang, hoch über dem Bach“ (darum braucht der Abt Wasser
  aus dem Teich der Müllerin), „stieg durch den Wald zur Müllerin hinauf“; 32 (S. 177) „stieg er hinauf zur Müllerin“;
  33 (S. 179) „stieg er zur Mühle hinauf“, „schickte ihn wieder hinab in seine Schmiede“; 34 (S. 181) „trug sie
  flussaufwärts heim“; 35 (S. 183) „kam am Bach entlang zum Kloster herüber“; 36 (S. 185) „ihren Wagen am Bach herab und
  dann hoch zum Kloster kommen“, „kam der Ritter quer übers Tal“.
- **Mitten, Rotes Buch** (PR #166): Wege nach der Karte (Wegtabelle in welt.md). de und en.
  14 (S. 141) „stieg durch den Wald zur Mühle hinauf“; 15 (S. 143) „am Bach entlang heimtragen“; 18 (S. 149) „quer übers
  Tal“; 19 (S. 151) „am Dorfteich vorbei über den Bach hinauf zum Gut“; 20 (S. 153) „der zum Beschlagen der Pferde
  heraufgekommen war“; 21 (S. 155) „am Dorf vorbei herunter“, „ritt quer übers Tal zum Meierhof“; 23 (S. 159) „kam mit
  einem Eimer talabwärts, schöpfte am Bach“; 24 (S. 161) „talaufwärts, am Dorf vorbei und über den Bach“, „durch den
  Wald zum Kloster hinunter“. Angeglichen: 2 „am Dorfteich vorbei über den Bach hinauf zum Gut“, 8 „am Bach entlang“.
- **welt.md:** der Teich vor dem blauen Tor heißt **Dorfteich**; neuer Abschnitt „Die Wege und das Brett“.
- **Mitten, Grünes Buch** (PR #166): Bei jedem Ke- oder Wu-Schritt (auf dem Brett ein Sternweg) führt der Weg quer
  übers Tal am Dorf vorbei; Anfänge und Enden bleiben auf den Höfen. de und en.
  2 (S. 117) „stieg quer übers Tal hinauf zum Gut“; 3 (S. 119) „im Dorf hatte man ihr von dem Raben erzählt“;
  5 (S. 123) „auf den Dorfplatz zurückkam“; 6 (S. 125) „am Dorf vorbei hinauf zur Mühle“; 7 (S. 127) „Brücke beim Dorf“;
  8 (S. 129) „kam übers Tal herüber“; 9 (S. 131) „ging hinüber ins Kloster“, „am Dorf vorbei zur Mühle hinauf“;
  10 (S. 133) „der gerade vom Dorf herüberkam“; 11 (S. 135) „Am Rain oberhalb des Dorfes“; 12 (S. 137) „kam übers Tal“,
  „im Dorf davon gehört“.
- **Schlussvignette** (PR #165, Fantasy-Ausgaben): nach jeder Geschichte und jeder Begegnung ein kleines Pentagramm im
  Kreis, zentriert, mit etwas Abstand, vor den Verweisen. Keine Geschichte läuft über.
- **Die Bücher kleiner** (PR #164, Fantasy-Ausgaben, S. 7–12): alle so groß wie das Buch der Abtei (12 % der
  Satzhöhe); das Buch der Begegnungen zeigt das ganze Brett mit allen Feldern, alle weiß, ohne Markierung. Das Buch
  steht mit einem \bigskip gleich unter dem Text statt am Fuß der Seite.
- **„Die fünf Bücher“: jeder Hof auf eigener Seite** (PR #162, Fantasy-Ausgaben, S. 7–12): Meierhof, Schmiede, Abtei,
  Rittergut, Mühle und die Rückkehr je auf einer Seite, unten das Buch des Hofes (`\hofbuch{Holz}` …
  `\hofbuch{Begegnungen}`, Bilder `bilder/buch-Holz.png` usw.; jetzt: Jans leeres Gemini-Buch
  `bilder/buch-leer.png`, auf dem Deckel schräg das Pentagame-Brett (pentpack, einfache Form), Ecke und Kreuzung
  in der Farbe des Hofes schwarz; beim Buch der Begegnungen ohne Markierung). Mitte und Achsen des Bretts nach Jans
  Hilfslinien (Mittelachse durch die Kerben des Rahmens, Querachse auf die Schließe), mit kräftigeren Linien; das Brett gedreht wie die Karte (PR #163,
  Blau/Mühle oben, im Uhrzeigersinn Meierhof, Schmiede, Kloster, Rittergut). Das Bild nimmt den Platz, der auf der Seite bleibt, höchstens 22 % der Satzhöhe. de und en.
- **„Die fünf Bücher“** (Jan, Overleaf; Korrekturen und Englisch PR #162, Fantasy-Ausgaben): weitere Initialen und
  Absätze; die Schmiede mit „hunderten von zwergengleichen Mitarbeitern“ und Hochöfen, der Ritt quer durchs Tal; die
  Abtei „einstmals weit berühmt“; Sir Roderick v. u. z. Drudenfuß; die Müllerin führt dem Reisenden die Hand, und er
  muss zu ihr zurück; „der gesellige Krüger“; der Leser ist zur Reise eingeladen. Korrigiert: „Mitarbeitern“,
  „umso“, „schwerfiel“, das doppelte „beschaulichen“, „Mühlteich“ statt „Weiher“ (der Weiher gehört zum Meierhof).
- **„Die fünf Helden“:** „nicht alles davon kann wahr sein“; **„Wie man die Geschichten liest“:** „etwa wie die Bäuerin
  auf den Schmied trifft“; **„Des Rätsels Lösung“:** „leider auch die Mathematik … mit heißem Bemühn“. Englisch nachgezogen.

## 14.12.2026

- **Unterführungszeichen** (PR #161, Fantasy-Ausgaben, Verzeichnis nach Figuren): im Deutschen das öffnende
  Anführungszeichen „ statt ″, im Englischen ” (ditto mark).
- **Verzeichnis nach Figuren zweispaltig** (PR #160, Fantasy-Ausgaben): enge Schildspalten, Nummern und Buchstaben
  rechtsbündig, Unterführungszeichen mittig unter den Schilden; zwei statt vier Seiten.
- **„Vom Ursprung des Pentagame“** (PR #159, Fantasy-Ausgaben): Statt „mehr Möglichkeiten, durch das Tal zu ziehen, als
  Sterne am Himmel“ zählt ein rechenkundiger Bruder aus Drudenruh, auf wie viele Weisen ein Fest verlaufen kann: mehr, als
  Engel auf der Spitze einer Nadel tanzen können. de und en.
- **Inhaltsverzeichnis** (PR #158, Fantasy-Ausgaben): Nummern 1–60 und Buchstaben A–U rechtsbündig in gleich breitem
  Kasten, sodass alle Titel fluchten.
- **Anhang gekürzt** (PR #157, Fantasy-Ausgaben): „Die fünf Elemente und das Orakel“ und „Wege durch die Geschichten“
  entfallen (auskommentiert), das erklärt jetzt der Reisende; die beiden Verzeichnisse bleiben. „Wie man die Geschichten
  liest“: der Satz über Ordnung der Fünf und Wege im Anhang entfällt. de und en.
- **„Des Rätsels Lösung“** (Jan, Overleaf; Englisch PR #157): ohne „mit heißem Bemühn“; der Satz zum schwarzen Wasser
  und der Verweis auf den Anhang auskommentiert; „etwas Einzigartiges: ein Pentagame-Orakelbuch“; neuer Schluss: die
  schöne Müllerin wiedersehen, Spenden, den zerbröselten Wehrturm wieder aufbauen. Korrigiert: „wiedersehen“ statt
  „wiederzutreffen“, „zerbröselten Wehrturm“ statt „zerbröstelten Wachturm“.
- **Inhaltsverzeichnis** (PR #157, Fantasy-Ausgaben): Die Begegnungen A–U stehen auf derselben Ebene wie die
  Geschichten 1–60; die Figurenköpfe („Schmied Sebald“ usw.) stehen nur noch im Text, nicht im Inhaltsverzeichnis.
- **„Des Rätsels Lösung“, Schluss** (PR #156): Der Reisende hofft auf ein wahres Pentagame-Orakelbuch, aus dem
  Erzeugendensystem der Elemente abgeleitet, und will es eines Tages in der Bibliothek von Drudenruh finden. de und en.
- **welt.md:** Der Reisende der Rahmengeschichte heißt Hans Janucek, Jans Alter Ego (nicht im Buch).
- **„Des Rätsels Lösung“ statt Nachwort** (PR #155, Fantasy-Ausgaben, S. 106): Der Reisende aus „Die fünf Bücher“ berichtet
  nach einem Jahr (mit Faust-Anklang): Die fremde Schrift in Drudenruh war chinesisch; das Pentagame als Versinnbildlichung
  des Wu Xing, wie das I Ging im Zweiersystem; die Höfe als Elemente, die Farben, die Wege am Rand (Nähren) und über
  Kreuz (Bändigen), die Geschichten als Verhältnisse mit Licht und Schatten, Beispiel Geschichte 1. Das bisherige
  Nachwort (die wirkliche Geschichte) heißt jetzt „Nachbemerkung“ und steht auskommentiert nach dem Anhang; alles bleibt
  in der Fiktion. „Wie man die Geschichten liest“: der Hinweis aufs Nachwort entfällt. de und en.
- **Nachwort** (Jan; Englisch PR #154): „noch im XX. Jahrhundert“ statt „1996“; en „back in the twentieth century“.
- **Fett: „Wie geht es weiter? Lies im Gelben Buch die 29“** (PR #154, Fantasy-Ausgaben): die ganze erste Empfehlung
  fett, „oder 33“ nicht. en: „**What happens next? Read 29 in the Yellow Book**, or 33.“ Im Orakel unverändert.
- **„Die fünf Bücher“, die Schmiede** (PR #153): „mit Gießerei, Drehbänken und Hammerwerk; ein wahres Ungetüm“ statt
  „mit Gießereibetrieb, Zerspanungstechnik und Schwermetallveredelung; ein wahrer Koloss“. de und en.
- **„Buch der Begegnungen“ statt „Buch des Krügers“** (PR #153, Fantasy-Ausgaben): Teiltitel, „Wie man die Geschichten
  liest“, Rahmengeschichte; en „The Book of Encounters“. Der Verweis unten heißt jetzt kürzer „Was tun … derweil? Lies
  Begegnung N oder S.“ (en „Read Encounter N or S.“), damit er auf eine Zeile passt.
- **„Die fünf Helden“** (Fantasy-Ausgaben, PR #153): „die Fünf, von denen die Bücher erzählen“ statt „die ringsum leben“
  (im Orakel unverändert). „Die fünf Bücher“: „später hochverehrten Abtes“ statt „Heiligen Abtes“, „Drudental“ statt
  „Pentatal“. welt.md: die Penta, Abschnitt zur Rahmengeschichte.
- **„Die fünf Bücher“: die Reise zu den fünf Höfen** (Jan; Korrekturen, Englisch und csquotes PR #153, Fantasy-Ausgaben,
  S. 3–10): Der Drudenwirt und das Buch der Begegnungen, dann die fünf Höfe heute (Meierhof, Schmiede als Fabrik, die
  verfallene Abtei, das verfallene Rittergut, die Mühle als Ausflugslokal), jeder mit seinem Buch, und die Einladung an
  den Leser. Korrigiert: Rechtschreibung, „Schulz“, „stattlichen“; der erste Ritt geht nach Südwesten aus dem Dorf und
  dann nach Nordosten zum Meierhof (so liegt er auf der Karte). Anführungszeichen jetzt mit \enquote (csquotes): »…«
  im Deutschen, “…” im Englischen, wie in den Geschichten.
- **„Die fünf Bücher“ fortgesetzt** (Jan; Englisch und der versehentlich gelöschte Winterabsatz PR #152, S. 3): das
  Brettspiel im Drudenkrug, die fünf Bücher auf den Höfen, die Fünf als sagenhafte frühere Bewohner.
- **„Die fünf Bücher“: Rahmengeschichte begonnen** (Jan; Korrekturen und Englisch PR #151, Fantasy-Ausgaben, S. 3):
  Ankunft der drei Reisenden im winterlichen Drudental, Einfahrt durchs Tor gegenüber, der Drudenkrug mit drei Kammern.
- **Neues Kapitel „Die fünf Bücher“** (PR #150, Fantasy-Ausgaben, S. 3): nach Pentagonien und der Karte, vor den fünf
  Helden; Text folgt (Jan). `kapitel/fantasy/{de,en}/buecher.tex`.
- **Anfänge** (PR #149): Die erste Figur kommt im ersten Absatz vor. de und en.
  15 Der Meiler (S. 143): Der Abt „schickte in die Schmiede nach Sebald, er solle ihn entzünden“.
  25 Der Schacht (S. 163): Die Müllerin „kam damit zu Agricola“.
  32 Der Fund (S. 177): Agricola sieht es „von der Klostermauer aus“ mit an.
  52 Die Probe (S. 217): Der Ritter zeigt die Münze „stolz herum, auch unten an der Mühle“.
- **34 Das Reisig neu geschrieben** (S. 181, PR #149): Statt Brombeeren, die der Abt ausgräbt, und einer Rodehacke vom
  Schmied nun Bertas Haselhecke über der Klostermauer. Agricola schneidet zurück, was überhängt; Berta bündelt das
  Reisig und gibt es dem Schmied, der seine Esse jeden Morgen neu entfachen muss. Im Herbst härtet der Schmied Agricolas
  stumpfe Hippe im Feuer aus diesem Reisig („Das, was dich bedrängt hat, kann zum Feuer werden, das dich härtet“). Am
  Ende schneidet Agricola nur noch im Herbst, Berta bringt das Reisig, Sebald brummt den ganzen Schatten. de und en.
- **Heimwege, Blaues Buch** (PR #149): wie beim Grünen Buch. de und en.
  49 Die Blüte (S. 211): Statt des Topfs beim Krüger treibt sich Sebald selbst eine Blume neben der Esse; er brummt den Spruch.
  50 Der Aufbruch (S. 213): Agricola sagt den Spruch auf dem Rückweg ins Kloster (statt Morgana).
  51 Die Schur (S. 215): Der Ritter denkt den Spruch auf dem Heimritt im neuen Umhang (statt Berta).
  52 Die Probe (S. 217): „Der Abt hörte im Kloster davon“.
  53 Die Auswahl (S. 219): Berta unter ihrem eigenen Baum, sie denkt den Spruch.
  54 Der Brunnen (S. 221): neuer Schlusssatz: Sebald deckt Morganas Dach und geht still in seine Schmiede.
  55 Der Neubeginn (S. 223): Agricola geht durch den Hafer zum Kloster und denkt den Spruch (statt Morgana).
  56 Die Rodung (S. 225): Berta denkt den Spruch auf dem Heimweg (statt Morgana).
  57 Das Aufscheinen (S. 227): neuer Schlusssatz: Der Ritter reitet gähnend heim und schläft bis Mittag.
  58 Die Klärung (S. 229): neuer Schluss: Der Ritter trägt die Klosterschaufel bis aufs Gut.
  59 Der Lehm (S. 231): Die Krüge stehen in Sebalds Schmiede; Morgana kommt herunter.
  60 Die Schwemme (S. 233): Berta sagt sich den Spruch im Sommer am Rain ihrer Felder (statt Agricola).
- **Heimwege, Weißes Buch** (PR #149): wie beim Grünen Buch. de und en.
  37 Der Speicher (S. 187): „Daheim sah sie auf ihre eigene leere Truhe“.
  39 Der Strom (S. 191): Agricola sagt den Spruch, als die Müllerin Mehl ins Kloster bringt.
  40 Die Suche (S. 193): Sebald fragt, „als der Ritter sein Pferd beschlagen ließ“.
  41 Die Mühle (S. 195): neuer Schlusssatz „Die Müllerin lachte und ließ das Schütz einen Spalt offen.“
  42 Der Fall (S. 197): Berta denkt daheim auf dem Meierhof an die alte Linde zurück und sagt sich den Spruch (statt Agricola).
  43 Die Scheite (S. 199): Sebald brummt, als Berta den nächsten Korb in die Schmiede bringt.
  44 Das Boot (S. 201): Die Müllerin kommt auf dem Heimweg zur Mühle vorbei.
  45 Die Wand (S. 203): Agricola sagt den Spruch auf dem Weg hinunter zum Kloster (statt Berta).
  46 Die Läuterung (S. 205): neuer Schlusssatz: Agricola steht oben am Tor und nickt.
  47 Die Obacht (S. 207): Berta sieht von ihrem Acker auf das kahle Gut und denkt den Spruch (statt Sebald); „sein Gut“ statt „seinen eigenen Hof“.
  48 Die Brunft (S. 209): Die Müllerin sitzt den Winter über allein in ihrer Mühle und sagt sich den Spruch (statt Berta).
- **Heimwege, Gelbes Buch** (PR #149): wie beim Grünen Buch. de und en.
  25 Der Schacht (S. 163): Die Müllerin sieht in den Schacht und sagt sich den Spruch auf dem Heimweg zur Mühle (statt des Ritters).
  26 Das Kraut (S. 165): Berta ruft den Spruch von ihrem Acker über die Klostermauer.
  27 Der Feuerstahl (S. 167): neuer Schlusssatz: Sebald geht hinunter zu seiner Esse, „wo das Feuer nie ausging“.
  28 Das Gestirn (S. 169): Sebald bringt Berta die Stummel; sie schmilzt sie daheim ein und denkt den Spruch.
  29 Der Tiegel (S. 171): „dachte er auf dem Heimritt“.
  30 Der Stall (S. 173): Die Müllerin legt schon ihr Tuch um, um heim zur Mühle zu stapfen.
  31 Die Beete (S. 175): Berta denkt den Spruch auf dem Heimweg an ihren eigenen, wild durcheinanderwachsenden Beeten.
  32 Der Fund (S. 177): neuer Schluss: Der Ritter reitet mit den Körnern heim; „Nun hatte er wirklich einen Schatz …“
  33 Der Ton (S. 179): Sebald knurrt den Spruch auf dem Heimweg.
  35 Die Gründung (S. 183): Die Müllerin sagt den Spruch von ihrer Tür aus, nicht Agricola.
  36 Der Behelf (S. 185): Der Ritter hängt daheim sein Schwert an die Wand und denkt den Spruch, nicht Agricola.
- **Heimwege, Rotes Buch** (PR #149): wie beim Grünen Buch. de und en.
  13 Die Reife (S. 139): Der Ritter ruft den Burschen am Dorfkrug den Spruch auf dem Weg hinauf zum Gut zu.
  14 Die Scheune (S. 141): Man erzählt es der Müllerin oben an der Mühle, sie schüttelt den Kopf.
  15 Der Meiler (S. 143): Berta legt daheim die erste Kohle auf und denkt den Spruch, statt dass der Abt ihn sagt.
  16 Die Jahresringe (S. 145): neuer Schluss: Die Müllerin legt das Scheit, in dem sie gelesen hat, daheim in der Mühle
  ins Feuer, denkt an Sebalds Winter und sagt sich den Spruch (statt Sebald am Ofen und Berta).
  17 Das Beet (S. 147): „dachte auf dem Rückweg ins Kloster“.
  18 Der Amboss (S. 149): Der Ritter denkt den Spruch, als er mit der blanken Klinge heimreitet.
  20 Die Pflugschar (S. 153): „auf dem Klosterfeld“; der Abt statt Sebald steht am Feldrand.
  21 Die Gemeinschaft (S. 155): Sebald rollt das Rad mit dem Reif zurück auf den Meierhof; Berta denkt den Spruch, nicht der Ritter.
  22 Die Sonnenwende (S. 157): „auf ihrem Acker“.
  23 Der Bruch (S. 159): Der Ritter führt den Klepper heim aufs Gut und denkt den Spruch (statt Sebald, der die Müllerin ansieht).
  24 Das Land (S. 161): Der Abt am Rand seines neuen Ackers denkt den Spruch, nicht Sebald.
- **Heimwege, Grünes Buch** (PR #149): Die Geschichten enden jetzt bei der dritten Figur, auf ihrem Hof oder auf dem Weg
  dorthin, denn dort beginnen beide Fortsetzungen. de und en.
  1 Das Haus (S. 115): Der Abt steigt früh zum Kloster hinauf und denkt den Schlussspruch, statt dass der Schmied ihn ruft.
  2 Die Auslese (S. 117): Der Schmied bringt dem Ritter den ersten Krug aufs Gut; der Ritter denkt den Spruch, nicht Berta.
  3 Das Nest (S. 119): „auf dem Dach der Mühle, bei der Müllerin“.
  4 Der Reif (S. 121): Der Ritter denkt den Spruch auf dem Heimritt, statt dass die Müllerin ihn Berta erklärt.
  5 Die Geduld (S. 123): neuer Schlusssatz „Den Blasebalg hatte der Schmied diesmal in der Schmiede gelassen.“
  6 Das Ufer (S. 125): „unten am Klosterufer“ statt „am Bach“.
  7 Der Eckstein (S. 127): „Den Block ließ er auf sein Gut fahren.“
  8 Der Acker (S. 129): Der Schmied brummt auf dem Weg hinunter zur Schmiede.
  9 Der Damm (S. 131): Die Müllerin sieht oben an der Mühle auf ihren vollen Teich und denkt den Spruch, nicht Berta.
  10 Der Anker (S. 133): Berta bringt die Reuse zur Mühle; die Müllerin sagt den Spruch statt des Ritters.
  11 Die Narbe (S. 135): Berta trägt das Stück Stamm ins Kloster; der Abt denkt den Spruch.
  12 Der Keller (S. 137): neuer Schlusssatz „Einen zweiten Krug schickte sie am nächsten Morgen hinunter in die Schmiede.“
- **Fantasy-Ausgabe: fünf Bücher und das Buch des Krügers** (PR #148): Statt „Bäuerin Berta beginnt“ usw. heißen die
  Teile „Das Grüne Buch – vom Meierhof“, „Das Rote Buch – aus der Schmiede“, „Das Gelbe Buch – aus dem Kloster“, „Das
  Weiße Buch – vom Rittergut“, „Das Blaue Buch – aus der Mühle“; die Begegnungen „Das Buch des Krügers“. Die Verweise
  nennen das Buch: „Wie geht es weiter? Lies im Gelben Buch die 29 oder 33“ (beide Empfehlungen zeigen immer ins selbe
  Buch), „Was tun … derweil? Lies im Buch des Krügers …“. „Wie man die Geschichten liest“ erklärt die Bücher. de und en.
- **welt.md: warum das Tor gegenüber** (PR #147): Verkehrsberuhigung (kein Durchgangsverkehr im Dorf) und Unparteilichkeit;
  im Buch bleibt die Begründung offen.
- **Kühe** (PR #146): 6 Das Ufer (S. 125) „von der Kuhweide der Bäuerin“ statt „von der Wiese der Bäuerin, auf der sie
  aufgewachsen war“; 9 Der Damm (S. 131) „bis die Kühe am Ufer im Schlamm stecken zu bleiben drohten“. de und en.
  welt.md: der Meierhof als Milchhof, Käse fürs Kloster.
- **24 Das Land** (S. 161, PR #146): „Dort wuchsen ihre Kräuter, und am Rand weideten ihre Schafe“ statt „Es lebte von
  ihrem Wasser, und dort wuchsen ihre Kräuter“. de und en.
- **Druweiler statt Pentadorf** (Einführung „Im Spiel“, S. 9, PR #145): zweimal, de und en.
- **„Vom Ursprung des Pentagame“ erweitert** (PR #145): Chronik von Drudenruh (von Mäusen angefressen), das Rechnungsbuch
  von 1432, „Kloster Drudenruh“ statt „Abtei vom Drudental“, die Regeln des Spiels als Bräuche auf den Wegen, das Ende
  nach drei Familien, der Lauf zur Linde. Im Weg stehen Heuwagen, Fässer und Holzstöße (Schafherden stehen nicht). de und en.
- **Neues Kapitel „Vom Ursprung des Pentagame“** (PR #144, Fantasy-Ausgaben): die Legende aus Pentagonien nach Jans
  Entwurf, nach den Begegnungen und vor dem Nachwort. de und en.
- **Neue Karte von Pentagonien** (S. 62, PR #143): die Winterkarte mit den Farben des Pentagame an Höfen und Toren
  (Jan, mit Gemini; Wehrturm oben am Pass), auf 1726 × 2304 Pixel hochgerechnet für den Druck. Ersetzt die alte Skizze in
  `orakel-map.png`, in beiden Büchern.

## 13.12.2026

- **welt.md: der Wehrturm steht oben am Pass** (PR #143), nicht beim Gut; er gehört zum Lehen des Ritters (wie auf Jans
  Winterkarte). Das Moor ist das sumpfige Stück unter der Mühle.
- **Fantasy-Ausgabe: Anhang ohne Mathematik** (PR #143): „Wege durch die Geschichten“ nur noch kurz (die beiden Runden,
  Jahreszeiten, höchstens acht Schritte; eigene Datei `wege.tex`); die ausführliche Fassung bleibt im Orakel. „Wie die
  Geschichten entstanden sind“ im Anhang gestrichen, das erzählt jetzt das Nachwort; „Wie man die Geschichten liest“
  verweist entsprechend.
- **Das rote Tor** (Pentagonien, S. 61, PR #143): „vor den rötlichen Felsen am Waldrand“ statt „wo Holz geschlagen wird“;
  in welt.md kein Backhaus mehr vor dem Tor. de und en.
- **Fantasy-Ausgabe: Inhaltsverzeichnis wieder deutsch** (PR #143): Seit #141 standen dort „Bäuerin Berta begins“ und
  „Appendix: Index by …“; die Sprachweiche wird jetzt gleich in der Präambel entschieden.
- **1 Das Haus** (S. 115, PR #141): „karrte sie sie hinunter zum Schmied“ statt „zum Schmied an den Dorfausgang“;
  die Schmiede liegt am Talausgang. de und en.
- **Porträt des Schmieds** (S. 64, PR #141): „Schmiede am Talausgang“ statt „am unteren Dorfausgang“. de und en.
- **Englische Fantasy-Ausgabe** (PR #141): `main-fantasy-en.tex` („Tales from Pentagonia“, `make fantasy-en`), mit allen
  Teilen wie die deutsche; neu übersetzt: Titelseite, „How to Read the Stories“, Anhang „The Five Elements and the Oracle“;
  Verweise, Gruppen und Verzeichnisse erzeugt `tools/fantasy.py` jetzt auch englisch.
- **Nachwort** (PR #141): neue Dateien `kapitel/fantasy/{de,en}/nachwort.tex` mit Platzhalter und Stichworten, in beiden
  Fantasy-Ausgaben nach den Begegnungen, vor dem Anhang. Erster Entwurf (kurz, ohne Technik) nach dem Nachwort des Orakels:
  das Spiel, die Farben des Wu Xing und das Orakel, die fünf Figuren und Pentagonien, warum mittelalterlich (bewusst, aber
  willkürlich; Geschichten in Gegenwart, Zukunft, auf See oder anderen Kontinenten wären möglich), die Arbeit mit Claude.

## 12.12.2026

- **„Wie man die Geschichten liest“: nicht „im Lauf eines Jahres“** (S. 61, PR #140): Wer allen Empfehlungen folgt, erlebt
  fast 33 Jahre; jetzt „Jahreszeit um Jahreszeit“ (en „season after season“). Auch in der neuen Fassung der Fantasy-Ausgabe.
- **Fantasy-Ausgabe: Einleitung neu** (PR #140, nicht in der Vorabfassung): „Wie man die Geschichten liest“ ohne Orakel und
  Wu Xing (eigener Text `lesen-allein.tex`): irgendwo aufschlagen und den Empfehlungen folgen, oder eine Folge von Figuren
  im Verzeichnis nachschlagen. „Dieses Buch folgt dem Pentagame-Orakel …“ und „Mit dem Orakel“ entfallen. Neu im Anhang:
  „Die fünf Elemente und das Orakel“ (die Ordnung der Fünf, das Orakel, wie die Geschichten entstanden sind).
- **Fantasy-Ausgabe: neuer Titel** (PR #139): „Geschichten aus Pentagonien“, Untertitel „Die schlaue Bäuerin, der starke
  Schmied, der arbeitsame Abt, der rechtschaffene Ritter und die weise Müllerin“ (vorher „Die Bäuerin, der Schmied, der Abt,
  der Ritter und die Müllerin. Geschichten aus dem Pentagame-Orakel“). Die Beiwörter stehen auch in welt.md.
- **Fantasy-Ausgabe: kleine Schilde mit Anfangsbuchstaben** (PR #138): In Kopfzeile und Verzeichnis zeigen die kleinen
  Schilde statt des Pentagramms den Anfangsbuchstaben (B, S, A, R, M), heller gefüllt, damit man die Figuren auch im
  Schwarzweißdruck unterscheidet.
- **Fantasy-Ausgabe: Initialen schwarz** (PR #138): für den Schwarzweißdruck alle Initialen schwarz statt in der Farbe des
  Elements; im Orakel bleiben sie farbig.
- **Ritter-Porträt: die Pflichtformel wieder ganz** (S. 66, PR #137): „Pflicht, Tal und Leute vor allem Unheil, Schaden und
  Ungemach zu schirmen und zu schützen, … wie es von alters her Recht und Brauch ist“; gerade ihre Länge ist komisch.
  Die übrigen Kürzungen bleiben. de und en.
- **21 Die Gemeinschaft gekürzt** (S. 155, PR #136): „und ein neues war so schnell nicht zu bekommen“, „angetrabt“,
  „denn nur beides zusammen ergab ein Rad“, „bis er hell leuchtete“ gestrichen; „der sonst oft nur von ferne zusah“ statt
  „der draußen am Dorfausgang …“ (die Schmiede liegt am Talausgang). de und en.
- **Nur ein Extrem „seit Menschengedenken“** (PR #136): Es bleibt der heißeste Sommer in 12. Sonst: 2 (S. 117) „eine Dürre,
  wie man sie lange nicht erlebt hatte“ (statt „wie sie keiner erlebt hatte“); 59 (S. 231) „so viel Wasser wie lange nicht“;
  60 (S. 233) Gras „so hoch wie seit Jahren nicht“; Begegnung Abt–Müllerin (S. 93) „höher als sonst“.
- **Bach statt Fluss** im Tal (PR #136): 60 (S. 233) zweimal, Begegnung Abt–Müllerin (S. 93); in 39 (S. 191) „die das Wasser
  kannte wie keiner“ und „nicht ins Wasser“. „Wo der Fluss ins Meer geht“ bleibt (das ist weit draußen).
- **11**: „nagelte er ein Hufeisen an den Stamm“.
- **11 Die Narbe** (S. 135, PR #136): Statt eines Eisenschilds mit Wappen schlägt der Ritter ein Hufeisen in den Birnbaum,
  zum Zeichen, dass der Baum ihm gehöre (ein Schild wäre teuer gewesen, lesen konnte kaum jemand, und es geht nur die
  beiden an). Der Abt sagt ohne „Mit der Zeit verliert er seine Macht …“ (L4); das erzählt die Geschichte selbst. de und en.
- **2 Die Auslese gekürzt** (S. 117, PR #136): „nichts so sehr wie“, „schnitt und erzog sie“, „und dagegen half kein
  Gießen“, „und beide sahen, wie wenig es war“, „bevor er sprach“, „und trug die Bütte selbst den Hang hinunter“
  gestrichen; der Ritter sagt ohne „Was jetzt in der Kelter liegt, ist dein Jahrgang …“ (L3), denn die Kelter kommt erst
  danach. de und en.
- **24 Das Land gekürzt** (S. 161, PR #136): Sonnentau und Bitterklee („ihre Kräuter“), „trockenen“, „an ihrem Teich“,
  „und Dämme bauen“ gestrichen; der Abt sagt nur noch drei Sätze aus dem Orakel, ohne „Wer danach Geduld hat, erntet
  reicher als zuvor“. de und en.
- **36 Der Behelf gekürzt** (S. 185, PR #136): von 232 auf 205 Wörter. Gestrichen: „auch“, „auf dem Speicherboden
  ausschütten“, „achtete auf Mäuse und Feuchtigkeit“, „stand er an der Speichertür“, „mit Brettern vom alten Wagen“,
  „kniehoch“, „im Auftrag des Grafen“. de und en.
- **14 Die Scheune gekürzt** (S. 141, PR #136): von 233 auf 213 Wörter. Gestrichen: „lud das halbe Dorf ein“, „ging er zur
  Müllerin“ (jetzt „wollte er von der Müllerin wissen“), „der den Sommer über nichts beiseitegelegt hatte“, „nachdenklich“,
  „den Hang herauf“. de und en.
- **45 Die Wand gekürzt und neu begründet** (S. 203, PR #136): von 237 auf 182 Wörter. Der Graf befiehlt den Turmbau
  wegen möglicher Plünderer über den Pass (statt „nach vielen Jahren im Dienst des Grafen wollte der Ritter auf seinem Gut
  bleiben“); der Abt schickt Quader und lässt dem Ritter zeigen, wie man baut, statt selbst zu kommen; abends kommt er
  vorbei. Gestrichen: der Großvater, „das obere Tal“, „auch ein freier“, die Dorfrede von der Furcht, „am Dorfrand
  entlang“, „ließ Mörtel mischen“, „Es war wie damals im Kloster“. de und en.
- **18 Der Amboss gekürzt** (S. 149, PR #136): von 237 auf 199 Wörter. Gestrichen: „am Dorfausgang“, „mitten zwischen die
  Felder“, die Gänse, „seit Jahren“, „als der Ritter fort war“, „und sah ihn eindringlich an“, „die er ausgebessert haben
  wollte“, „sorgfältig“. de und en.
- **6 Das Ufer gekürzt** (S. 125, PR #136): von 256 auf 201 Wörter. Gestrichen: die Kühe, „und Sand“, die Schnur um das
  Bündel, „umsichtig“, „ging am Dorf vorbei“, „und so bleibe es“, „wo früher nur Geröll gelegen hatte“. de und en.
- **Porträt des Ritters gekürzt** (S. 66 der Vorabfassung, PR #136): von 205 auf 141 Wörter, so lang wie die anderen
  (117–147). Gestrichen: Geschwister, Urkunden des Abts, die Pferde und die Hörigen „auf kargem Land, deren Abgaben kaum
  für den Hafer reichen“; die Pflichten des Vogts auf das Wesentliche verkürzt. de und en.
- **Wappen der fünf Helden von unten verankert** (S. 65–69 der jetzigen Zählung, PR #135): Das Wappen steht auf allen
  fünf Personenseiten in derselben Höhe über der Fußzeile, in beiden Büchern. Ausgemessen: über dem Wappen auf der
  längsten Seite (Ritter) weniger Platz als darunter; seit dem gekürzten Ritter-Porträt in beiden Büchern in voller Größe.
- **Fantasy-Ausgabe: Verzeichnisse in den Anhang** (PR #135): Die Tabelle steht nicht mehr vorn, sondern als „Anhang:
  Verzeichnis nach Figuren“ hinten; dazu neu „Anhang: Verzeichnis nach Titeln“, alphabetisch ohne Artikel („Nest, Das“),
  Geschichten mit Zahl, Begegnungen mit Buchstabe.
- **Fantasy-Ausgabe: Enden wie im Orakel** (PR #134, nicht in der Vorabfassung): unter Geschichten und Begegnungen keine kursive Zeile „wer an wem“ mehr; die erste Empfehlung „Wie geht es weiter?“ fett, wie die Einleitung sagt.

## 11.12.2026

- **3 Das Nest gekürzt** (S. 119, PR #133): Der Rabe ist nicht mehr „noch flaumig und zu schwach zum Fliegen“, bekommt keine
  „Fleischstückchen“ mehr, duckt sich nicht bei jedem Donner, und sein Gefieder glänzt nicht mehr blau; „frei“ am Schluss
  gestrichen. Handlung und Sprüche unverändert, de und en.
- **Fantasy-Ausgabe: weniger Platz nach dem Spruch** (PR #133): Der Spruch unter der Überschrift steht ohne `\epigraph`
  (dessen leere Quellenzeile kostete eine Zeile). Seither läuft keine Geschichte mehr über (vorher 3, 6, 45, 56).
- **Initialen für „Pentagonien“ und „Die fünf Helden“** (S. 61 und 63, PR #132): „W“ in der Farbe der Erde (das Land, die Mitte), „I“ in Dunkelgrau (gehört keiner Figur). Damit das Tal auf eine Seite passt, ist diese Seite im Orakel um eine Zeile verlängert.
- **Fantasy-Ausgabe: Wappenschilde statt Kreise** (PR #131, nicht in der Vorabfassung): Im Verzeichnis stehen statt der Namen die kleinen Schilde der Figuren, in der Kopfzeile statt der Kreise mit den chinesischen Zeichen ebenfalls die Schilde.
- **Neues Kapitel „Pentagonien“** (S. 61–62, PR #130): Das Tal und die Karte stehen jetzt unter „Pentagonien“ (englisch „Pentagonia“); „Die fünf Helden“ beginnt danach als eigenes Kapitel (S. 63) mit den Fünf, „Wie man die Geschichten liest“ und den Porträts. Auch in der Fantasy-Ausgabe. Das Orakel wird dadurch 2 Seiten länger (253 statt 251).
- **Das Tal** (S. 61, Jan über Overleaf): Druweiler liegt „in seiner Mitte auf einer Anhöhe“; die Drude fließt „aus dem Tal in die Ebene“. Englisch nachgezogen.
- **12, Plünderer als Gerücht** (S. 137, PR #129): „Im heißesten Sommer seit Menschengedenken hieß es, Plünderer zögen
  durchs Land“ (statt „zogen Plünderer durchs Land“); englisch „there was talk of plunderers roaming the land“.
  welt.md: Durchs Tal zieht außer Pilgern niemand; die Plünderer tauchen nie auf und werden nie erklärt.
- **welt.md**: Vorbilder runder Dörfer (Eguisheim, Circulades, Lucignano, Rundlinge) statt Drusenheim; die Kuppe ist
  niedrig, der Brunnen in der Mitte macht das Dorf verteidigbar.
- **Das Tal, Jans Fassung** (S. 61): Drudental, Druweiler, Drudenberge; Dorf mit fünf engen Eingängen; Platz mit
  Kirchlein, Brunnen, Linde und Runenstein; die fünf Tore mit ihren Plätzen; die fünf Güter; die Drude. Durchgesehen
  (PR #128): Tippfehler „aneinander“; Himmelsrichtungen an Karte und welt.md angeglichen (Meierhof östlich der
  Mühle statt südwestlich, Rittergut im Nordwesten statt Nordosten); „aus dem Tal.“ statt „, aus dem Tal heraus.“,
  damit die Seite im Orakel nicht überläuft. Englische Fassung neu.
  Die Drude ist ein Bach, kein Fluss: „Ein Bach, die Drude, …“, „Lehmgrube am Bach“.
- **welt.md**: Druweiler liegt auf einer Kuppe, früher Thingplatz, Fluchtburg oder Heiligtum (Hintergrund, nie erklärt).
- **„Die fünf Helden“ neu gefasst** (S. 61–63, PR #127): Statt eines Absatzes mit den „saftigen Auen“ und der Karte
  darunter jetzt eine ganze Seite über das Tal (Bach, Drude, Graf und Stadt; die fünf Anwesen im Kreis; die Wege über
  Kreuz, das Dorf in der Mitte mit Hecke und fünf Toren und den Plätzen davor; Anger, Dorfkrug, Pilgerherberge), dann die
  Karte auf einer ganzen Seite, dann die Fünf und ihre Elemente und „Wie man die Geschichten liest“. Texte in
  `kapitel/fantasy/<sprache>/land.tex` und `fuenf.tex`, gemeinsam für beide Bücher. Seitenzahl des Buchs unverändert.
- **Fantasy-Ausgabe wie das Orakel gegliedert** (PR #127): Die fünf Helden dort ebenfalls mit Tal, ganzseitiger Karte,
  „Wie man die Geschichten liest“ als Abschnitt, dann jede Figur auf eigener Seite mit Initiale, Wappen und Verweisen
  auf ihre Geschichten und Begegnungen (`build/fantasy/<sprache>/held/`; Wappen jetzt in `tex/wappen.tex`).
- **Das Tal, zweite Fassung** (S. 61, PR #127): Pilgerherberge gestrichen (die Pilger übernachten im Kloster);
  „Die Wege zwischen diesen Höfen“; keine Begründung mehr, warum die Wege am Dorf vorbeiführen; statt Hecke mit Toren
  ein Ring aus Häusern mit fünf Eingängen (wie Eguisheim); der Satz, dass jeder durch das Tor gegenüber kommt, entfällt
  (gehört in die Fortsetzungsgeschichte); am Anger statt Glockenstuhl die Dorfkirche und daneben ein alter Stein mit
  rätselhaften Zeichen.
- **welt.md**: „Tore“ statt „Etter“; Ring der Häuser; Dorfkirche und Stein am Anger (die frühere Regel „keine Dorfkirche“
  ist damit aufgehoben; Messe, Heilige und Feste weiterhin nicht); Pilger im Kloster. Glockenstuhl in Begegnung A bleibt (Kirchen haben einen); die Kirche in den Geschichten möglichst gar nicht.
- **33 Die Ziegel** (S. 179, PR #126): Der Abt formt die Ziegel „drüben an der Lehmgrube vor dem Dorf“ und legt sie
  „auf das Brachfeld daneben“ (statt „auf die Wiese“); „am Feldrand“ statt „am Wiesenrand“; der Schmied „klopfte auf
  die Ziegel“ statt „klopfte an“. welt.md: woher Lehm und Ton kommen.
- **welt.md: die fünf Tore und ihre Plätze**: Tränke und Furt (blau, Süden), Bleiche (weiß), Krautgärten (grün),
  Backhaus am Wald mit rötlichen, erzhaltigen Felsen (rot, Nordwest), Lehmgrube (gelb); wo gebacken und gebrannt wird.
- **Wahlspruch des Abts** (PR #126): „Ara et labora“ („Pflüge und arbeite“) statt „Ora et labora“; S. 65 (de/en).
- **welt.md**: Eine Kapelle (eher ein Schrein) gibt es, sie wird nie erwähnt. Idee des Laufs zum Tanzplatz unter der Linde
  vermerkt (noch nicht in den Geschichten); Torsteine wieder verworfen.
- **Der Fluss heißt die Drude** (nur `welt.md`): Der Bach wird unterhalb des Klosters zur Drude; die Aue liegt dort unten,
  ums Dorf ist der Boden steinig, darum führen die Wege über Kreuz am Dorf vorbei und nicht geradewegs zu den Toren.
- **Friedhof, aber keine Dorfkirche** (nur `welt.md`): Das Religiöse bleibt mit Absicht übertragbar (das Kloster könnte
  auch ein buddhistisches sein). Das Dorf hat einen ummauerten Friedhof, die Mönche liegen im Kloster; keine Kirche,
  keine Messe, keine Heiligen, keine christlichen Feste. (Ein Eintrag „Kapelle und Kirchhof“ vom selben Tag ist
  damit zurückgenommen.)
- **Kräuterkundig** (PR #126): Geschichte 25 (S. 163) „Die kräuterkundige Müllerin brauchte für ihren Trank reines Wasser“
  (englisch „The miller, who knew her herbs, …“).
- **Die beiden Frauen besser unterscheidbar** (PR #126; englisch „the old woman“, „the fair one“):
  - Müllerin als „die alte Frau“, wo sie schon eingeführt ist: 5 (S. 123), 6 (S. 125), 16 (S. 145).
  - Müllerin „knirschte sie“: 3 (S. 119).
  - Bäuerin als „die Schöne“ bzw. „die schöne Bäuerin“, wo der Ritter im Spiel ist: 10 (S. 133), 36 (S. 185),
    44 (S. 201), 51 (S. 215), 53 (S. 219).
  - Klares Subjekt: 49 (S. 211) „Die Bäuerin konnte sie nicht vergessen.“; Begegnung R (S. 105) „sagte sich Morgana“.
- **Eindeutige Subjekte** (PR #126), wo „sie“ Bäuerin oder Müllerin meinen konnte:
  Geschichte 4 (S. 121) „Die Müllerin ging zum Ritter.“; 50 (S. 213) „Sie gab die Schafe der Bäuerin, …:
  Die solle sie in ihren Stall nehmen; …“; 56 (S. 225) „Früher, das wusste Morgana noch, …“ (englisch entsprechend).
- **Krüger statt Wirt** (PR #126): Der Wirt des Dorfkrugs heißt jetzt „der Krüger“, englisch „the taverner“.
  Geändert in Begegnung N (S. 97, „der Krüger aus dem Dorf“), Geschichte 48 (S. 209, „Sohn des Krügers“),
  49 (S. 211, „Fenster des Krügers“), 54 (S. 221, „Scheune des Krügers“) und in `daten/fantasy/de/welt.md`.
