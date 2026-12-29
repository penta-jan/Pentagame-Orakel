import json,re,numpy as np
from scipy.spatial import cKDTree
R_='/home/claude/reise/';D=json.load(open('/tmp/g/daten_land3.json'))
T={(47,48):'Du führst die Esel über die Westerberge und reitest durch die Steppe hinab ins Tal des Trockenflusses',(48,47):'Du reitest durch die Steppe hinauf und führst die Esel über die Westerberge bis ans Steinmeer',(26,27):'Du gehst durch die Wälder nach Norden und fährst mit dem Schlitten über den zugefrorenen Kratersee nach Osten',(27,26):'Du gehst nach Westen durch die Wälder, fährst mit dem Schlitten über den zugefrorenen Kratersee und steigst hinab nach Süden'}
for (a,b),t in T.items():
    for e in D['e'][a-1]:
        if e[0]==b:e[1]=t;e[2]=0;e[3]={47:2040,48:2040}.get(a,2480)
D['n']['47-48'][:3]=['Gebirgsweg',2,'Über die Westerberge und durch die Westliche Steppe.'];D['n']['26-27'][:3]=['Weg über den Kratersee',2,'Der See ist auf der Südseite das ganze Jahr gefroren. So kommt man an der Schlucht vorbei.']
H=json.load(open('handel_neu.json'));D['hv'].update(H);json.dump(D,open(R_+'daten_v27.json','w'),ensure_ascii=False);D['v'].update(H)
s5=open('sandmeer5.py').read();Kl=np.load('klima.npz');a=s5.index("WK=(");c=s5.index("OA_=(1,15");ns=dict(np=np,D=D,U=Kl['U'],tq=cKDTree(Kl['Q']),SEE=list(H));exec(s5[a:c],ns);hm=lambda x:round(float(1/np.mean(1/x)),2)
W=lambda k:[[hm(t[[9,10,11,0]]),hm(t[[3,4,5,6]]),hm(np.r_[t[[1,2]],t[[7,8]]])] for t in(ns['fahrt'](k,0),ns['fahrt'](k,1))]
N={'14-33':'Aus dem Norden zur Schlangeninsel. Fisch, Salz und Töpferware gegen Salzfleisch und alles, was in den Lagerhäusern liegt.','24-59':'Quer über den Ozean. Holz und Stein aus dem Norden gegen Ziegel und Kakao.'}
s=open(R_+'handel.yaml').read().rstrip('\n')+'\n'
for k,v in H.items():
    km=int(round(np.linalg.norm(np.diff(np.array(v),axis=0),axis=1).sum()*2600,-1));s+=f'  {k}: {{art: see, km: {km}, abschnitte: [[{km}, see, schiff]], wind: {W(k)}, linie: nein, notiz: "{N[k]}"}}\n'
open(R_+'handel.yaml','w').write(s)
y=open(R_+'wege.yaml').read()
for k,z in {'47-48':'art: land, km: 2040, abschnitte: [[130, gebirge, schotter], [200, gebirge, pfad], [330, steppe, pfad], [490, gebirge, weglos], [750, steppe, pfad], [140, kultur, strasse]], auf: 2300, ab: 3600, paesse: [[870, 2400]], notiz: "Über die Westerberge (Jan, 28.12.: gerader, kein Umweg um die Berge)."','26-27':'art: land, km: 2480, abschnitte: [[130, wald, schotter], [400, gebirge, pfad], [190, wald, pfad], [610, eis, schlitten], [420, wald, weglos], [180, wald, pfad], [440, eis, schlitten], [110, gebirge, schotter]], auf: 4000, ab: 2200, paesse: [[450, 2100], [2370, 3200]], notiz: "Über den zugefrorenen Kratersee, nördlich an der Schlucht vorbei, zuletzt über den Gletscher."'}.items():
    y,n=re.subn(rf'^  {k}: .*$',lambda m:f'  {k}: {{{z}}}',y,flags=re.M);assert n==1
open(R_+'wege.yaml','w').write(y)
o=open(R_+'orte.yaml').read();a=o.index("Das Jagdhaus am Trockenfluss liegt eigentlich gleich hinter den Bergen");b=o.index("\n",a)
o=o[:a]+"Das Jagdhaus am Trockenfluss liegt hinter den Westerbergen, {meilen 48} Meilen im Westen. Man führt die Esel über den Pass, {pass 48} Fuß hoch, und das dauert länger, als es von unten aussieht, denn einen Weg gibt es im oberen Teil nicht. Dahinter reitet man lange durch die Steppe bergab, und zuletzt kommt eine gute Straße zwischen Feldern, auf der auch Kutschen fahren. Dafür rechnet man {dauer 48}."+o[b:]
open(R_+'orte.yaml','w').write(o)
