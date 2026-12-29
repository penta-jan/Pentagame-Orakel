import json,re,numpy as np
from scipy.spatial import cKDTree
B='/tmp/g/v29_sicher/';R_='/home/claude/reise/'
X=np.load('/tmp/g/schwinde.npy',allow_pickle=True).item();neu,sm,P8,P42=X['neu'],X['sm'],X['P8'],X['P42']
D=json.load(open(B+'daten_v27.json'));N=json.load(open(B+'namen_v27.json'));K={w['n']:w for w in D['w']};r4=lambda v:[[round(float(x),4) for x in p] for p in v];L=lambda v:np.linalg.norm(np.diff(np.array(v,float),axis=0),axis=1).sum()*2600
rd=lambda x:int(round(x,-1))
K[8]['p']=r4([P8])[0];K[42]['p']=r4([P42])[0]
for k,v in neu.items():D['v'][k]=r4(v)
for k,s in sm.items():D['sm'][k]=s
D['kanu']['8-40']=X['kanu'];kan=L(neu['8-40'][:X['kanu'][1]+1])
# Landabschnitte
b=open('/tmp/g/wege_bau.py').read();pre,rest=b.split("E={}\n",1);D0=json.loads(json.dumps(D));e45=sm['17-45'][0][1];D0['v']['17-45']=r4(neu['17-45'][e45:]);ks=('40-42','17-45')
D0['n']['17-45'][0]='Gebirgsweg'
for i in range(60):D0['e'][i]=[q for q in D0['e'][i] if f'{min(i+1,q[0])}-{max(i+1,q[0])}' in ks]
for i in range(60):
    for q in D0['e'][i]:q[1]='wandern';q[2]=0;q[3]=rd(L(D0['v'][f'{min(i+1,q[0])}-{max(i+1,q[0])}']))
pre=pre.replace("D=json.load(open('/home/claude/globus/daten.json'))","D=D0");ns=dict(D0=D0);exec(pre+"E={}\n"+rest.split("open('/home/claude/reise/roh.yaml'")[0],ns);Z={re.match(r'  (\S+):',l).group(1):l for l in ns['out']};print(Z)
# Wind (aus sandmeer5.py)
Kl=np.load('/tmp/g/klima.npz');Q,U=Kl['Q'],Kl['U'];tq=cKDTree(Q);s5=open('/tmp/g/sandmeer5.py').read();a=s5.index("WK=(");c=s5.index("OA_=(1,15");n2=dict(np=np,D=D,U=U,tq=tq,SEE=[]);exec(s5[a:c],n2);fahrt=n2['fahrt']
def wind(k):
    r=[]
    for q in(0,1):
        t=fahrt(k,q);r.append([round(float(1/np.mean(1/t[[9,10,11,0]])),2),round(float(1/np.mean(1/t[[3,4,5,6]])),2),round(float(1/np.mean(1/np.r_[t[[1,2]],t[[7,8]]])),2)])
    return r
y=open(B+'wege.yaml').read()
def z(k,s,w=True):
    global y
    y,n=re.subn(rf'^  {k}: .*$',lambda q:f'  {k}: {{'+s+(f', wind: {wind(k)}' if w else '')+(', notiz: "'+NO[k]+'"' if k in NO else '')+'}',y,flags=re.M);assert n==1
NO={'15-42':'Der Quellenfluss fließt unter dem Stein denselben Weg.','1-46':'Über das Holzfällerlager (42); bei der Kupferhütte ein Tunnel unter dem Gebirge hindurch.','46-47':'Bis 42 derselbe Weg wie 1-46, dann mit dem Segelwagen an der Westküste entlang nach Süden.','17-45':'Über das Rasthaus (8) und das Holzfällerlager (42).','34-43':'Über das Rasthaus (8).','40-42':'Den Quellenfluss hinunter, zuletzt über der Schlucht. Die Stämme schwimmen allein.','42-47':'An der Westküste des Steinmeers entlang.'}
st=lambda k:rd(sum(L(neu[k][i:j+1]) for i,j in sm[k]))
z('7-8',f"art: land, km: {st('7-8')}, abschnitte: [[{st('7-8')}, steinmeer, segelwagen]], auf: 100, ab: 300")
z('8-12',f"art: land, km: {st('8-12')+510}, abschnitte: [[{st('8-12')}, steinmeer, segelwagen], [510, gebirge, pfad]], auf: 2300, ab: 1500, paesse: [[{st('8-12')+240}, 3100]]")
z('15-42',f"art: land, km: {st('15-42')+140}, abschnitte: [[140, steppe, schotter], [{st('15-42')}, steinmeer, segelwagen]], auf: 300, ab: 100")
z('42-47',f"art: land, km: {st('42-47')}, abschnitte: [[{st('42-47')}, steinmeer, segelwagen]], auf: 600, ab: 100")
z('1-46',f"art: land, km: {st('1-46')+1570}, abschnitte: [[140, steppe, schotter], [{st('1-46')}, steinmeer, segelwagen], [980, steppe, weglos], [340, gebirge, pfad], [110, gang, fuss]], auf: 1100, ab: 300")
z('46-47',f"art: land, km: {st('46-47')+1430}, abschnitte: [[110, gang, fuss], [340, gebirge, pfad], [980, steppe, weglos], [{st('46-47')}, steinmeer, segelwagen]], auf: 700, ab: 500")
m=re.search(r'km: (\d+), abschnitte: \[(.*?\])\], auf: (\d+), ab: (\d+)(, paesse: (\[.*\]))?\}',Z['17-45']);S0=st('17-45')+80;ps=eval(m.group(6)) if m.group(6) else []
z('17-45',f"art: land, km: {S0+int(m.group(1))}, abschnitte: [[80, steppe, schotter], [{st('17-45')}, steinmeer, segelwagen], {m.group(2)}], auf: {int(m.group(3))+300}, ab: {int(m.group(4))+300}"+(f", paesse: {[[p[0]+S0,p[1]] for p in ps]}" if ps else ''))
q=st('34-43');z('34-43',f"art: land, km: {q+2480}, abschnitte: [[50, steppe, schotter], [{q}, steinmeer, segelwagen], [270, wald, weglos], [1450, wald, pfad], [710, gebirge, pfad]], auf: 4100, ab: 3100, paesse: [[{q+50+2060}, 2600]]")
s=re.search(r'\{(.*)\}',Z['40-42']).group(1);z('40-42',s,False)
kn=rd(kan);z('8-40',f"art: kanu, km: {kn+1010}, abschnitte: [[{kn}, sumpf, kanu], [1010, gebirge, pfad]], auf: 1900, ab: 1500, paesse: [[{kn+470}, 2200]]",False)
open(R_+'wege.yaml','w').write(y)
# Texte
pl=lambda p:f'{round(90-np.degrees(np.arccos(p[0])))}° hoch am Himmel'
K[8].update(z=f'{round(np.degrees(np.arcsin(P8[2])))}° Nord, warm, mit Trockenzeit',h=pl(P8),x='Rasthaus zwischen Sumpf und Stein, wo der Große Strom unter dem Steinmeer verschwindet; auf der einen Seite liegen Kanus, auf der anderen stehen Segelwagen',o='Nordhafen des Steinmeers für Segelwagen und Anlegestelle für Kanus; hier kreuzen sich die Wege über den Stein')
K[42].update(z=f'{round(np.degrees(np.arcsin(P42[2])))}° Nord, warm, mit Trockenzeit',h=pl(P42),a='Steinküste',x='Holzfällerlager am großen Schluckloch, in dem der Quellenfluss unter dem Steinmeer verschwindet; vorher holt man die Stämme heraus',o='Westhafen des Steinmeers für Segelwagen, am Ende des Quellenflusses; hier kreuzen sich die Wege über den Stein',u='Steppe diesseits der Schlucht, Wald jenseits; im Süden der schwarze Lavastein',r='Felskante zwischen Schlucht und Steinmeer')
T={(7,8):'Du fährst mit dem Segelwagen über das Steinmeer nach Westen bis an den Rand der Sümpfe',(12,8):'Du fährst mit dem Segelwagen über das Steinmeer bis an den Rand der Sümpfe',(15,42):'Du fährst mit dem Segelwagen über das Steinmeer, dem unterirdischen Fluss entgegen',(42,40):'Du wanderst am Quellenfluss entlang flussauf nach Norden',(40,42):'Du wanderst am Quellenfluss entlang flussab, bis er verschwindet',(42,47):'Du fährst mit dem Segelwagen an der Küste des Steinmeers entlang nach Süden',(47,42):'Du fährst mit dem Segelwagen an der Küste des Steinmeers entlang nach Norden, bis dort ein Fluss verschwindet'}
for (a,b_),tx in T.items():
    for e in D['e'][a-1]:
        if e[0]==b_:e[1]=tx
D['n']['40-42'][0]='Weg am Quellenfluss';D['n']['40-42'][2]='Zu Fuß mit Packpferd. Zuletzt führt er oben an der Schlucht entlang.'
if [42,4] not in D['o']:D['o'].append([42,4])
def nm(g,i,a,b_):
    e=N[g][i-1];assert a in e[1],(g,i,e[1]);e[1]=e[1].replace(a,b_)
nm('L',10,'mit 40, 42 und 43','mit 40 und 43');nm('G',17,'bei 40 und 42','bei 40');nm('W',6,'mit 42; ','');nm('L',42,'am Ufer 2, 7, 8 und 47','am Ufer 2, 7, 8, 21, 42 und 47')
T1=np.load('/tmp/g/teile1.npz')['L'];tt=cKDTree(np.load('/tmp/g/netz.npz')['S']);i42=T1[tt.query(P42)[1]];i8=T1[tt.query(P8)[1]];print('Landschaften',[(i+1,e[1],e[2]) for i,e in enumerate(N['L']) if e[0] and T1[tt.query(np.array(e[0])/np.linalg.norm(e[0]))[1]] in(i42,i8)],i42,i8)
json.dump(D,open(R_+'daten_v27.json','w'),ensure_ascii=False);json.dump(N,open(R_+'namen_v27.json','w'),ensure_ascii=False)
