import json,re
R_='/home/claude/reise/';B='/tmp/g/v28_sicher/'
D,N=json.load(open('/tmp/g/hafen21_dn.json'));Z=json.load(open('/tmp/g/hafen21_seg.json'))
K={w['n']:w for w in D['w']}
K[21].update(z='32° Süd, heiß und trocken',h='40° hoch am Himmel',a='Steinküste',r='Felskante zwischen Steinmeer und Schlucht',u='Steppe und nackter Stein; im Norden der schwarze Lavastein, im Westen die Große Schlucht',
 o='Hafen für Segelwagen an der Südküste des Steinmeers, am großen Wasserfall; hier laufen die Wege aus dem Süden zusammen',x='Karawanserei am großen Wasserfall, wo der Strom aus dem Stein bricht; der Südhafen des Steinmeers')
T={(15,21):('Du fährst mit dem Segelwagen über das Steinmeer nach Süden zum großen Wasserfall',2),(21,15):('Du fährst mit dem Segelwagen über das Steinmeer zur Oase',2),(19,21):('Du wanderst nach Norden zum großen Wasserfall',0),(21,19):('Du wanderst nach Süden, bis der Strom wieder aus der Schlucht kommt',0),(20,21):('Du wanderst nördlich um die Gletscher herum zum großen Wasserfall',0),(21,20):('Du wanderst nach Südosten, nördlich um die Gletscher herum',0),(21,26):('Du wanderst nach Süden bis unter die Gletscher',0),(26,21):('Du wanderst nach Norden zum großen Wasserfall',0),(26,28):('Du wanderst nach Norden zum großen Wasserfall und fährst mit dem Segelwagen über das Steinmeer zur Oase',2),(28,26):('Du fährst mit dem Segelwagen über das Steinmeer zum großen Wasserfall und wanderst nach Süden bis unter die Gletscher',2)}
for (a,b),(t,ar) in T.items():
    for e in D['e'][a-1]:
        if e[0]==b:e[1],e[2]=t,ar
for k in('19-21','20-21','21-26'):D['n'][k][0]='Weg zum Südhafen';D['n'][k][2]=''
if [21,4] not in D['o']:D['o'].append([21,4])
N['L'][35][1]=N['L'][35][1].replace('mit 21 und 26','mit 26');N['G'][13][1]=N['G'][13][1].replace('bei 20, 21 und 26','bei 20 und 26');N['V'][16][1]=N['V'][16][1].replace('bei 21, ','')
json.dump(D,open(R_+'daten_v27.json','w'),ensure_ascii=False);json.dump(N,open(R_+'namen_v27.json','w'),ensure_ascii=False)
y=open(B+'wege.yaml').read()
def z(k,s):
    global y
    y,n=re.subn(rf'^  {k}: .*$',lambda q:f'  {k}: '+s,y,flags=re.M);assert n==1
hol=lambda k:re.search(r'\{.*\}',Z[k]).group(0)
z('15-21','{art: land, km: 1540, abschnitte: [[110, steppe, schotter], [1430, steinmeer, segelwagen]], auf: 100, ab: 300, wind: [[0.55, 0.78, 0.57], [0.43, 1.21, 0.73]], notiz: "Der Große Strom fließt unter dem Stein denselben Weg."}')
for k in('19-21','20-21','21-26'):z(k,hol(k)[:-1]+', notiz: "'+{'19-21':'An der Großen Schlucht entlang, meistens mit etwas Abstand.','20-21':'Nördlich um die Gletscher herum.','21-26':'Die ersten drei Viertel derselbe Weg wie nach 19.'}[k]+'"}')
z('26-28','{art: land, km: 2980, abschnitte: [[1030, wald, pfad], [150, wald, weglos], [380, wald, pfad], [190, steppe, pfad], [130, steppe, schotter], [990, steinmeer, segelwagen], [110, steppe, schotter]], auf: 2900, ab: 2700, paesse: [[270, 1500]], wind: [[0.45, 1.25, 1.06], [0.46, 1.33, 1.14]], notiz: "Führt durch den Südhafen (21)."}')
a='[2340, fluss, hinab], [1240, unterfluss, hinab]]}, notiz: "Stromab auch mit dem Boot: den Quellenfluss hinunter, in der Lavaröhre weiter, in der Oase kommt er ans Licht. Hinauf geht es nicht."'
assert a in y;y=y.replace(a,'[2340, fluss, hinab], [1240, steinmeer, segelwagen]]}, notiz: "Stromab auch mit dem Boot: den Quellenfluss hinunter bis vor den Wasserfall am Rand des Steinmeers, dann mit dem Segelwagen. Unter dem Stein fährt niemand."')
y=re.sub(r"^  unterfluss: .*\n","",y,flags=re.M);open(R_+'wege.yaml','w').write(y)
g=open(B+'globus.py').read()
g=g.replace("Du fährst mit dem Boot den Quellenfluss hinab, dann unter der Erde weiter, und kommst in der Oase wieder ans Licht (nur stromabwärts)","Du fährst mit dem Boot den Quellenfluss hinab bis vor den Wasserfall am Rand des Steinmeers und dann mit dem Segelwagen zur Oase (nur stromabwärts)").replace("[], ['Boot']]","[], ['Boot', 'Segelwagen']]").replace("zuerst auf dem Fluss, dann unter der Erde:","den Fluss hinab bis vor den Wasserfall, dann mit dem Segelwagen:").replace("k in ('17-18', '28-29', '34-36')","k in ('17-18', '28-29', '34-36')")
open(R_+'globus.py','w').write(g)
w=open(B+'wasser.yaml').read()
for a,b in[
 ('"Kein Fluss. Ein Wüstenbach, der nur nach der Schmelze Wasser hat, und Brunnen."','"Großer Strom, 17.500 m³/s, wie der Mississippi. Er kommt unter dem Steinmeer hervor und stürzt auf mehreren Meilen Breite rund 500 Fuß aus der Felswand in die Große Schlucht, siebenmal der Niagara. Man hört ihn schon einen Tag vorher, bei Südwind sieht man die Wolke meilenweit draußen auf dem Stein. Oben an der Kante ist es trocken, dort gibt es keinen Bach; das Wasser holt man mit Seilwinden aus der Schlucht. Befahren lässt sich der Strom weder unter dem Stein noch in der Schlucht."'),
 ("Unbewohnt; gut 20 Meilen neben den Wegen 15–21 und 26–28","Am östlichen Ende liegt 21 Die Karawanserei, der Südhafen des Steinmeers"),
 ("8 Meilen neben den Wegen 19–20 und 19–21","Einen Tagesmarsch von 19"),
 ("5.000 m³/s, zweimal der Niagara. Wer mit dem Boot von 42 nach 15 will, muss hier umsteigen","5.000 m³/s, zweimal der Niagara. Wer mit dem Boot von 42 nach 15 will, steigt hier in den Segelwagen um; unter dem Stein fährt niemand"),
 ("rund 220 Fuß, 1.250 m³/s","rund 220 Fuß, 1.250 m³/s. Auf der Bootsfahrt von 42 trägt man das Boot hier herum"),
 ("[Großer Strom, -32, -42,","[Großer Strom, -32.1, -42.3,")]:
    assert w.count(a)==1,a;w=w.replace(a,b)
open(R_+'wasser.yaml','w').write(w)
o=open(B+'orte.yaml').read()
a=re.search(r"    Zum Kräuterhaus sind es \{meilen 26\}.*\n",o).group(0)
o=o.replace(a,"    Zum Kräuterhaus sind es {meilen 26} Meilen. Man segelt {meilen 26 steinmeer} Meilen nach Süden bis zur Karawanserei, wo das Steinmeer aufhört und der Große Strom aus der Felswand stürzt. Die meisten bleiben dort länger als geplant. Danach reitet man durch ein Stück Steppe, und dann beginnt der Wald, in dem man dem Pfad nicht immer trauen sollte. Er führt über einen Pass, {pass 26} Fuß hoch, bis unter die Gletscher. Das Ganze dauert {dauer 26}, und den größten Teil davon geht man zwischen Bäumen.\n")
open(R_+'orte.yaml','w').write(o)
