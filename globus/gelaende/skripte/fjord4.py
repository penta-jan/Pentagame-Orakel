import json,re,sys,math
R_='/home/claude/reise/';D=json.load(open('/tmp/g/fjord_D.json'));N=json.load(open('/tmp/g/v37_sicher/namen_v27.json'));K={w['n']:w for w in D['w']}
P=json.load(open('/tmp/vor.json'))['w'][12]['p'];K[13].update(p=P,a='Steinküste',z='32° Nord, warm, mit Trockenzeit',h='51° hoch am Himmel',r='flaches Ufer an der tiefsten Bucht des Steinmeers',
 x='Dreschplatz am Ufer des Steinmeers, am Ende der nördlichsten Bucht; dahinter Kornfelder und Wald',o='Hafen für Segelwagen am Ende der nördlichsten Bucht des Steinmeers',u='Kulturland und Grassteppe zwischen Steinmeer und Laubwald',
 fa='Körnerfresser ziehen mit der Reife vom Ufer in die Felder hinauf. Falken folgen ihnen.')
K[11].update(x='Hirtenlager auf der Landenge zwischen Kratersee und Steinmeer; am anderen Ufer des Sees liegt Eis',o='Anlegeplatz für Segelwagen am Ende einer schmalen Steinbucht',u='Bergweide und Grassteppe zwischen dem großen Kratersee und einer Bucht des Steinmeers')
K[12].update(x='Felsenkeller im Kraterrand, warme Wüstenmulde zwischen Gletschern, am Ende einer Bucht des Steinmeers',o='Anlegeplatz für Segelwagen am Ende einer schmalen Steinbucht')
K[20].update(x='Ein einziger Acker am Rand der Salzwüste, am Ende einer Bucht des Steinmeers zwischen den Gletschern',o='Anlegeplatz für Segelwagen am Ende einer schmalen Steinbucht')
for n in(11,12,13,20):
    if [n,4] not in D['o']:D['o'].append([n,4])
T={(1,11):('Du fährst mit dem Segelwagen über das Steinmeer und durch eine schmale Bucht ins Kahle Gebirge',2),(11,1):('Du fährst mit dem Segelwagen durch die Bucht hinaus aufs Steinmeer und zur Oase',2),
(8,12):('Du fährst mit dem Segelwagen quer über das Steinmeer und durch eine schmale Bucht ins Kahle Gebirge',2),(12,8):('Du fährst mit dem Segelwagen durch die Bucht hinaus und quer über das Steinmeer bis an den Rand der Sümpfe',2),
(17,20):('Du fährst mit dem Segelwagen über das Steinmeer und durch eine schmale Bucht zwischen die Gletscher',2),(20,17):('Du fährst mit dem Segelwagen durch die Bucht hinaus aufs Steinmeer und zur Oase',2),
(13,15):('Du fährst mit dem Segelwagen aus der Bucht hinaus und über das Steinmeer zur Oase',2),(15,13):('Du fährst mit dem Segelwagen über das Steinmeer bis ans Ende der nördlichsten Bucht',2),
(7,13):('Du fährst mit dem Segelwagen über das Steinmeer bis ans Ende der nördlichsten Bucht',2),(13,7):('Du fährst mit dem Segelwagen aus der Bucht hinaus und an der Küste entlang nach Steinhafen',2),
(13,18):('Du wanderst nach Osten durch den Wald, über den Oasenfluss und durch die Steppe',0),(18,13):('Du wanderst nach Westen durch die Steppe, über den Oasenfluss und durch den Wald bis ans Steinmeer',0),
(13,23):('Du wanderst nach Nordosten durch die Wälder ins Tal des Moorflusses',0),(23,13):('Du wanderst nach Südwesten durch die Wälder bis ans Steinmeer',0)}
for (a,b),(t,f) in T.items():
    e=[e for e in D['e'][a-1] if e[0]==b];assert len(e)==1,(a,b);e[0][1],e[0][2]=t,f
D['n']['7-13'][:3]=['Über das Steinmeer',0,''];D['n']['13-18'][:3]=['Waldweg',2,'Durch den Oasenfluss führt eine Furt.'];D['n']['13-23'][:3]=['Waldweg',2,'']
N['L'][19][1]=re.sub(r'^','mit 13; ',N['L'][19][1]) if 'mit ' not in N['L'][19][1] else N['L'][19][1];N['L'][20][1]=N['L'][20][1].replace('mit 13 und 18','mit 18');N['G'][6][1]=N['G'][6][1].replace('bei 7 und 13','bei 7')
print(N['L'][19][1:3],N['L'][20][1:3],N['F'][7][1:3])
json.dump(D,open(R_+'daten_v27.json','w'),ensure_ascii=False);json.dump(N,open(R_+'namen_v27.json','w'),ensure_ascii=False,separators=(',',':'))
y=open(R_+'wege.yaml').read()
Z={'1-11':'art: land, km: 1550, abschnitte: [[130, steppe, schotter], [1420, steinmeer, segelwagen]], auf: 200, ab: 100, wind: [[0.4, 0.61, 0.49], [0.35, 1.15, 0.91]], notiz: "Zuletzt durch eine schmale Steinbucht im Kahlen Gebirge."',
'8-12':'art: land, km: 3400, abschnitte: [[3400, steinmeer, segelwagen]], auf: 200, ab: 100, wind: [[0.55, 0.58, 0.48], [0.43, 0.98, 0.65]], notiz: "Zuletzt durch eine schmale Steinbucht im Kahlen Gebirge."',
'17-20':'art: land, km: 3170, abschnitte: [[90, steppe, schotter], [3080, steinmeer, segelwagen]], auf: 200, ab: 200, wind: [[0.56, 0.77, 0.63], [0.52, 1.1, 0.67]], notiz: "Zuletzt durch eine schmale Steinbucht zwischen den Gletschern."',
'13-15':'art: land, km: 2760, abschnitte: [[2700, steinmeer, segelwagen], [60, steppe, schotter]], auf: 100, ab: 100, wind: [[1.12, 0.44, 0.66], [0.68, 0.58, 0.45]]',
'7-13':'art: land, km: 2290, abschnitte: [[2290, steinmeer, segelwagen]], auf: 100, ab: 100, wind: [[0.89, 0.52, 0.55], [1.0, 0.5, 0.63]], notiz: "An der Nordküste des Steinmeers entlang, südlich an der Oase 17 vorbei."',
'13-18':'art: land, km: 1380, abschnitte: [[150, wald, schotter], [500, wald, pfad], [210, wald, pfad], [380, steppe, pfad], [140, steppe, schotter]], auf: 1700, ab: 1800, notiz: "Durch den Oasenfluss führt eine Furt."',
'13-23':'art: land, km: 2000, abschnitte: [[150, wald, schotter], [1500, wald, pfad], [350, wald, schotter]], auf: 1600, ab: 2900',
'34-43':'art: land, km: 5110, abschnitte: [[60, steppe, schotter], [1930, steinmeer, segelwagen], [190, steppe, schotter], [270, wald, weglos], [1950, wald, pfad], [710, gebirge, pfad]], auf: 4600, ab: 3400, paesse: [[4730, 2600]], wind: [[0.89, 0.81, 0.56], [1.03, 0.71, 0.56]], notiz: "Über Kautschukmarkt (8); von dort zu Fuß am Rand der Steinbucht entlang nach Norden."'}
for k,s in Z.items():
    y,c=re.subn(rf'^  {k}: .*$',lambda m:f'  {k}: {{{s}}}',y,flags=re.M);assert c==1
open(R_+'wege.yaml','w').write(y)
w=open(R_+'wasser.yaml').read();a='"Kein Fluss am Ort, ein Bach. Der Oasenfluss ist 40 Meilen entfernt."';assert a in w;w=w.replace(a,'"Kein Fluss am Ort, nur Bäche aus dem Wald. Der Oasenfluss ist gut zwei Wochen entfernt; auf dem Weg nach 18 geht man durch eine Furt."');open(R_+'wasser.yaml','w').write(w)
