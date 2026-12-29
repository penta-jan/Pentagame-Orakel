# Neue Wege in wege.yaml eintragen; Lage, Umgebung, Texte der Kulissen; Ergebnis: daten_v27.json, namen_v27.json (noch in km)
import json,re,numpy as np,math
from scipy.spatial import cKDTree
R_='/home/claude/reise/';Z=np.load('/tmp/g/netz.npz');S,h=Z['S'],Z['h'];t=cKDTree(S);z=np.load('/tmp/g/sandmeer.npz');m,oase=z['m'],z['oase'];vg=np.load('/tmp/g/veg.npz')['v']
D=json.load(open(R_+'daten_km.json'));N=json.load(open(R_+'namen_km.json'));E=json.load(open('/tmp/g/sandwege.json'));P={int(k):np.array(v) for k,v in json.load(open('/tmp/g/sandmeer_P.json')).items()}
K={w['n']:w for w in D['w']};VP=np.array(json.load(open('/tmp/g/sandmeer_v.json')))
hh=h.astype(float).copy();hh[m]=.42;hh[oase>0]=.45
for n in(1,15,17,28,34,47):K[n]['p']=[round(float(x),4) for x in P[n]]
# --- Abschnitte wie in wege_bau.py
b=open('/tmp/g/wege_bau.py').read();pre,rest=b.split("E={}\n",1);ns={}
pre=pre.replace("D=json.load(open('/home/claude/globus/daten.json'))","D=D0");code=pre+"E={}\n"+rest.split("open('/home/claude/reise/roh.yaml'")[0]
D0=json.loads(json.dumps(D))
km={}
for k,e in E.items():
    if not isinstance(e,dict):continue
    a,b_=map(int,k.split('-'));km[k]=int(round(e['km'],-2));D0['v'][k]=e['v'];D['v'][k]=e['v'];D0['n'][k][0]='';D0['uw'].pop(k,None)
    for x,y in((a,b_),(b_,a)):
        for q in D0['e'][x-1]:
            if q[0]==y:q[1]='wandern';q[2]=0;q[3]=km[k]
for i in range(60):D0['e'][i]=[q for q in D0['e'][i] if f'{min(i+1,q[0])}-{max(i+1,q[0])}' in km]
code=code.replace("vg=np.load('/tmp/g/veg.npz')['v']","vg=np.load('/tmp/g/veg.npz')['v'].copy();vg[M_]=16;vg[OA_]=7;h=H_").replace("'wueste','wueste']","'wueste','wueste','steinmeer']").replace("if y=='bergweide':ge='gebirge'","if y=='bergweide':ge='gebirge'\n            if y=='steinmeer':ge='steinmeer'").replace("            if ge=='eis'","            if ge=='steinmeer':w='segelwagen'\n            if ge=='eis'")
ns=dict(D0=D0,M_=m&(oase==0),OA_=oase>0,H_=hh);exec(code,ns);neu={re.match(r'  (\S+):',l).group(1):l for l in ns['out']}
y=open(R_+'wege.yaml').read()
def e_(k,**kw):pass
for k,l in neu.items():
    y,n=re.subn(rf'^  {k}: .*$',lambda q:l,y,flags=re.M);assert n==1,k
y=re.sub(r"  gang:  .*\n  untermeer: .*\n","  gang:       {fuss: [zu Fuß mit Lampen, 22]}                    # Stollen unter dem Gebirge\n  steinmeer:  {segelwagen: [Segelwagen, 150]}                    # glatter Lavastein, fast immer Wind\n  unterfluss: {hinab: [Boot unter der Erde, 45]}                 # nur stromabwärts\n",y)
y=re.sub(r"  flug:  .*\n","",y)
open('/tmp/g/wege_neu.yaml','w').write(y)
for k in neu:print(neu[k])
json.dump([D,N,km],open('/tmp/g/zwischen.json','w'))
# --- von Hand
def zeile(k,s):
    global y
    y,n=re.subn(rf'^  {k}: .*$',lambda q:f'  {k}: '+s,y,flags=re.M);assert n==1,k
def paesse_putzen(q):
    l=q.group(0);ab=eval(re.search(r'abschnitte: (\[\[.*?\]\])',l).group(1).replace(', ',",").translate({}) if 0 else re.sub(r'([a-z_]+)',r"'\1'",re.search(r'abschnitte: (\[\[.*?\]\])',l).group(1)))
    ps=eval(re.search(r'paesse: (\[\[.*?\]\])',l).group(1));g=[]
    for p in ps:
        s=0
        for a in ab:
            s+=a[0]
            if p[0]<=s:
                if a[1]!='steinmeer' and p[1]>=1500:g.append(p)
                break
    return re.sub(r', paesse: \[\[.*?\]\]',f', paesse: {g}' if g else '',l)
for k in neu:y=re.sub(rf'^  {k}: .*paesse.*$',paesse_putzen,y,flags=re.M)
print(re.search(r'^  1-46: .*$',y,re.M).group(0));print(re.search(r'^  46-47: .*$',y,re.M).group(0))
zeile('1-46','{art: land, km: 3500, abschnitte: [[100, steppe, schotter], [2150, steinmeer, segelwagen], [800, steppe, weglos], [340, gebirge, pfad], [110, gang, fuss]], auf: 1100, ab: 300, hand: ja, notiz: "Bei der Kupferhütte ein Tunnel unter dem Gebirge hindurch, dahinter weglose Steppe bis zur Westküste des Steinmeers."}')
zeile('46-47','{art: land, km: 2300, abschnitte: [[110, gang, fuss], [340, gebirge, pfad], [1100, steppe, weglos], [750, steinmeer, segelwagen]], auf: 700, ab: 500, hand: ja, notiz: "Bis zur Küste derselbe Weg wie 1-46, dann mit dem Segelwagen an der Westküste entlang nach Süden."}')
zeile('47-48','{art: land, km: 2800, abschnitte: [[550, steinmeer, segelwagen], [1130, steppe, weglos], [160, wald, weglos], [290, steppe, weglos], [480, wald, pfad], [190, kultur, strasse]], auf: 700, ab: 1700, hand: ja, notiz: "Südlich um die Westerberge herum, kein Pass."}')
def haenge(k,s):
    global y
    y,n=re.subn(rf'^(  {k}: .*)\}}$',lambda q:q.group(1)+', '+s+'}',y,flags=re.M);assert n==1,k
haenge('15-42','stromab: {von: 42, abschnitte: [[120, wald, pfad], [2340, fluss, hinab], [1240, unterfluss, hinab]]}, notiz: "Stromab auch mit dem Boot: den Quellenfluss hinunter, in der Lavaröhre weiter, in der Oase kommt er ans Licht. Hinauf geht es nicht."')
haenge('17-18','stromab: {von: 18, abschnitte: [[1290, fluss, hinab], [1050, unterfluss, hinab]]}, notiz: "Stromab auch mit dem Boot: den Oasenfluss hinunter bis zum See beim Steinmetzdorf, in der Lavaröhre weiter bis zur Oase. Hinauf geht es nicht."')
haenge('42-47','notiz: "Hinunter durch den Wald an die Nordwestbucht des Steinmeers, dann mit dem Segelwagen nach Süden."')
haenge('28-47','notiz: "Fast ganz über das Steinmeer, die kürzeste Überfahrt zu einer Oase."')
y=y.replace('hand: ja, notiz: "Oben nur Wildwechsel','hand: ja, notiz: "Oben nur Wildwechsel');open(R_+'wege.yaml','w').write(y)
# --- Kulissen
TX={1:dict(o='Oase im Steinmeer, Anlegeplatz für Segelwagen',u='grüner Krater mitten im schwarzen Lavastein; innen Savanne'),
15:dict(o='Oase im Steinmeer; hier kommt der unterirdische Strom ans Licht. Anlegeplatz für Segelwagen',u='grüner Krater mitten im schwarzen Lavastein; innen Buschwald und ein Quellsee'),
17:dict(x='Gärten in der Asche der Brandsavanne, unten am Quellsee',o='Oase im Steinmeer; hier kommt ein unterirdischer Fluss ans Licht. Anlegeplatz für Segelwagen',u='grüner Krater mitten im schwarzen Lavastein; innen Savanne und ein Quellsee'),
28:dict(x='Sternwarte in der blühenden Savanne, weit weg von jedem anderen Licht',o='Oase im Steinmeer, Anlegeplatz für Segelwagen',u='grüner Krater mitten im schwarzen Lavastein; innen blühende Savanne'),
34:dict(o='Oase im Steinmeer, Anlegeplatz für Segelwagen',u='grüner Krater mitten im schwarzen Lavastein; innen Gestrüpp'),
47:dict(x='Wachturm mit Leuchtfeuern an der Küste des Steinmeers',o='Hafen für Segelwagen an der Westküste des Steinmeers',u='Steinwüste und Steppe, davor der schwarze Lavastein',a='Steinküste'),
2:dict(x='Weingarten am Rand der großen Wüste, an einer Bucht des Steinmeers',o='Hafen für Segelwagen an der Ostküste des Steinmeers'),
7:dict(x='Steinmetzdorf am See, gleich dahinter beginnt das Steinmeer',o='Ort am See, Hafen für Segelwagen an der Nordostküste des Steinmeers'),
8:dict(x='Rasthaus zwischen Sumpf und Stein; auf der einen Seite liegen Kanus, auf der anderen stehen Segelwagen',o='Anlegestelle für Kanus und Hafen für Segelwagen, an der Nordküste des Steinmeers',u='Sümpfe und Savanne, dahinter das Steinmeer'),
12:dict(o='Talausgang'),18:dict(x='Schmiede für Meteoreisen in der Steinwüste',o='Talausgang am Fluss'),20:dict(x='Ein einziger Acker am Rand der Salzwüste',o='Talausgang'),
26:dict(x='Kräuterhaus am Waldrand, unter den Gletschern des Kraterrands',o='Brücke am Talausgang'),29:dict(x='Goldgießerei am Rand der Grassteppe',o='Talausgang'),45:dict(x='Bauplatz im Buschwald vor der Bergwand',o='Talausgang'),
21:dict(x='Karawanserei in der Dornwüste, wo die Wege zum Steinmeer zusammenlaufen',o='Talausgang'),36:dict(x='Wirtshaus an der Weggabelung im tiefen Wald',o='Talausgang'),43:dict(x='Warme Mulde im ewigen Eis, in der Mitte die Feuerstelle',o='Talausgang'),
46:dict(x='Kupferhütte in kahler Steppe am Tunnelmund',o='Talausgang, Tunnel unter den Westerbergen'),11:dict(o='Talausgang'),13:dict(o='Talausgang'),27:dict(o='Talausgang'),42:dict(o='Talausgang')}
for n,d in TX.items():K[n].update(d)
for n in(1,15,17,28,34):K[n]['a']='Oase'
for n in(1,15,17,28,34,47):
    p=P[n];la=math.degrees(math.asin(p[2]));b_=round(abs(la));zz=K[n]['z'].split(', ',1)[1];K[n]['z']=('am Äquator' if b_<=3 else f"{b_}° {'Nord' if la>0 else 'Süd'}")+', '+zz;H_=round(90-math.degrees(math.acos(p[0])));K[n]['h']='fast senkrecht über dir' if H_>70 else f'{H_}° hoch am Himmel'
    print(n,K[n]['z'],K[n]['h'])
print('Reste',[(w['n'],f_,w[f_]) for w in D['w'] for f_ in 'roux' if re.search('Hochebene|Flug|Tunnel|grau|Kessel',w[f_])])
D['h']=[];D['sch']=[];D['o']=[q for q in D['o'] if q[0] not in(8,)]+[[n,4] for n in(1,2,7,8,15,17,28,34,47)]
GEB={2:'zum Sonnengebirge',13:'zum Sonnengebirge',18:'zum Sonnengebirge',29:'zum Sonnengebirge',36:'zum Sonnengebirge',11:'zum Kahlen Gebirge',21:'zum Kahlen Gebirge',20:'zum Kahlen Gebirge',26:'zum Kahlen Gebirge',27:'zum Kahlen Gebirge',46:'zu den Westerbergen',47:'zur Westküste',42:'zur Wetterwand',43:'zu den Nordbergen',45:'zu den Nordbergen'}
FEST={(46,47):'Du gehst durch den Tunnel unter dem Gebirge und fährst mit dem Segelwagen die Küste entlang nach Süden',(47,46):'Du fährst mit dem Segelwagen die Küste entlang nach Norden und gehst durch den Tunnel unter dem Gebirge',(47,48):'Du fährst mit dem Segelwagen nach Süden und wanderst um die Westerberge herum ins Tal',(48,47):'Du wanderst südlich um die Westerberge herum und fährst mit dem Segelwagen die Küste hinauf',(42,47):'Du steigst zum Steinmeer hinab und fährst mit dem Segelwagen nach Süden',(47,42):'Du fährst mit dem Segelwagen über das Steinmeer nach Norden und steigst zur Wetterwand hinauf',(7,8):'Du fährst mit dem Segelwagen über das Steinmeer bis an den Rand der Sümpfe',(8,7):'Du fährst mit dem Segelwagen über das Steinmeer zum Sonnengebirge',(8,12):'Du fährst mit dem Segelwagen über das Steinmeer zum Kahlen Gebirge',(12,8):'Du fährst mit dem Segelwagen über das Steinmeer bis an den Rand der Sümpfe'}
D['uw']={};D['sm']={k:e['sm'] for k,e in E.items() if isinstance(e,dict)};D['ut']=E['unter']
for k in neu:
    a,b_=map(int,k.split('-'));D['n'][k][0]='Über das Steinmeer';D['n'][k][1]=0;D['n'][k][2]=''
    for u,v_ in((a,b_),(b_,a)):
        for q in D['e'][u-1]:
            if q[0]==v_:q[1]=FEST.get((u,v_)) or ('Du fährst mit dem Segelwagen über das Steinmeer '+GEB[v_] if u in(1,15,17,28,34) else 'Du fährst mit dem Segelwagen über das Steinmeer zur Oase');q[2]=2
# --- Namen
T1=np.load('/tmp/g/teile1.npz');T5=np.load('/tmp/g/teile5.npz');im=lambda p:bool(m[t.query(np.array(p)/np.linalg.norm(p))[1]])
def neu_punkt(lab,i):
    k=lab==lab[t.query(alt)[1]]
    r=k&~m
    if r.sum()<900:return None,0
    ran=cKDTree(S[~r]);q=S[r];d=ran.query(q[::7])[0];return q[::7][d.argmax()].round(4).tolist(),r.sum()/k.sum()
for g,lab in(('L',T1['L']),('T',T5['t'])):
    for i,e in enumerate(N[g]):
        alt=np.array(e[0])/np.linalg.norm(e[0])
        if g=='L' and i==41:e[0]=[round(float(v),4) for v in (np.array([.97,.05,-.22])/np.linalg.norm([.97,.05,-.22]))];e[1]=f'mit 1, 15, 17, 28 und 34, am Ufer 2, 7, 8 und 47; glatter Lavastein; {(m.sum()*4*np.pi*2600**2/len(S))/1e6:.1f} Mio. km², am Äquator'.replace('.',',',1).replace(',5 Mio','.5 Mio') ;e[2]='Steinmeer';print(e);continue
        if im(e[0]):
            p,ant=neu_punkt(lab,i+1);print(g,i+1,e[2],p,round(float(ant),2));e[0]=p
            if p is None:e[1]='liegt jetzt im Steinmeer';e[2]=''
            else:e[1]=re.sub(r'[\d.,]+( Mio\.)? km²','Rest am Rand des Steinmeers',e[1])
def kuerze(e,plus=''):
    v=[p for p in e[3] if not im(p)];
    if len(v)<3:e[0]=None;e[3]=[];e[1]='liegt jetzt im Steinmeer';return
    e[3]=v;e[0]=v[len(v)//2];e[1]=e[1]+plus
for i in(13,41):kuerze(N['F'][i-1],'; versickert im Steinmeer')
kuerze(N['F'][39],'; kommt aus dem Steinmeer hervor');kuerze(N['F'][34],'; kommt aus dem Steinmeer hervor')
for e in N['C']:
    if any(im(p) for p in e[3]):kuerze(e)
for g in 'SVW':
    for e in N[g]:
        if e[0] and im(e[0]):e[0]=None;e[1]='liegt jetzt im Steinmeer';e[2]=''
for e in N['V']:
    if 'bei 47' in e[1]:e[0]=VP.round(4).tolist();v47=1
alt47=np.array(json.load(open(R_+'daten_km.json'))['w'][46]['p']);vk=[]
for p,a in D['vk']:
    q=np.array(p)/np.linalg.norm(p)
    if im(q):continue
    vk.append([VP.round(4).tolist() if np.linalg.norm(q-alt47)<.06 else p,a])
D['vk']=vk;D['s']=[q for q in D['s'] if q!=[42,47]]
json.dump(D,open(R_+'daten_v27.json','w'),ensure_ascii=False);json.dump(N,open(R_+'namen_v27.json','w'),ensure_ascii=False)
