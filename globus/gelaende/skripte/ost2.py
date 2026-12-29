import json,re,numpy as np
from scipy.spatial import cKDTree
B='/tmp/g/v30_sicher/';R_='/home/claude/reise/'
X=np.load('/tmp/g/ost.npy',allow_pickle=True).item();neu,sm,P2=X['neu'],X['sm'],X['P2']
D=json.load(open(B+'daten_v27.json'));N=json.load(open(B+'namen_v27.json'));K={w['n']:w for w in D['w']};r4=lambda v:[[round(float(x),4) for x in p] for p in v];L=lambda v:np.linalg.norm(np.diff(np.array(v,float),axis=0),axis=1).sum()*2600
rd=lambda x:int(round(x,-1))
K[2]['p']=r4([P2])[0]
for k,v in neu.items():D['v'][k]=r4(v)
for k,s in sm.items():D['sm'][k]=s
# Landabschnitte
b=open('/tmp/g/wege_bau.py').read();pre,rest=b.split("E={}\n",1);D0=json.loads(json.dumps(D));e27=sm['27-34'][0][0];D0['v']['27-34']=r4(neu['27-34'][:e27+1]);ks=('2-57','2-29','27-34')
for k in ks:D0['n'][k][0]='Gebirgsweg'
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
NO={'2-7':'An der Ostküste des Steinmeers entlang.','2-57':'Den Klaren Fluss hinunter, neben der Schlucht.','27-34':'Über den Osthafen (2).','28-29':'Über das Steinmeer zum Osthafen (2), dann durch die Wüste.'}
st=lambda k:rd(sum(L(neu[k][i:j+1]) for i,j in sm[k]))
def tl(k):
    m=re.search(r'km: (\d+), abschnitte: \[(.*?\])\], auf: (\d+), ab: (\d+)(, paesse: (\[.*\]))?\}',Z[k]);return int(m.group(1)),m.group(2),int(m.group(3)),int(m.group(4)),eval(m.group(6)) if m.group(6) else []
z('2-7',f"art: land, km: {st('2-7')}, abschnitte: [[{st('2-7')}, steinmeer, segelwagen]], auf: 100, ab: 100")
z('1-2',f"art: land, km: {st('1-2')+140}, abschnitte: [[140, steppe, schotter], [{st('1-2')}, steinmeer, segelwagen]], auf: 0, ab: 200")
for k in('2-57','2-29'):
    s_=re.search(r'\{(.*)\}',Z[k]).group(1);z(k,s_,False)
km,ab,u,d_,ps=tl('27-34');z('27-34',f"art: land, km: {km+st('27-34')+80}, abschnitte: [{ab}, [{st('27-34')}, steinmeer, segelwagen], [80, steppe, schotter]], auf: {u}, ab: {d_}"+(f", paesse: {ps}" if ps else ''))
km,ab,u,d_,ps=tl('2-29');S0=140+st('28-29');z('28-29',f"art: land, km: {km+S0}, abschnitte: [[140, steppe, schotter], [{st('28-29')}, steinmeer, segelwagen], {ab}], auf: {u}, ab: {d_}"+(f", paesse: {[[p[0]+S0,p[1]] for p in ps]}" if ps else ''))
open(R_+'wege.yaml','w').write(y)
# Texte
pl=lambda p:f'{round(90-np.degrees(np.arccos(p[0])))}° hoch am Himmel'
K[2].update(z=f'{abs(round(np.degrees(np.arcsin(P2[2]))))}° Süd, heiß und trocken',h=pl(P2),a='Steinküste',x='Osthafen des Steinmeers über der großen blauen Quelle, in der der Klare Fluss ans Licht kommt; an den Hängen darunter Weingärten',o='Osthafen des Steinmeers für Segelwagen, an der Quelle des Klaren Flusses; hier beginnt der Weg nach Drudien',u='Wüste und Steppe, im Westen der schwarze Lavastein, nach Osten die Schlucht')
K[31].update(t='Die Lagunenstadt',x='Große Stadt auf Inseln in der Lagune, dazwischen Gemüsegärten, dahinter der Hafen')
T={(1,2):'Du fährst mit dem Segelwagen über das Steinmeer nach Osten bis zur großen blauen Quelle',(7,2):'Du fährst mit dem Segelwagen an der Ostküste des Steinmeers entlang nach Süden',(2,7):'Du fährst mit dem Segelwagen an der Ostküste des Steinmeers entlang nach Norden zum Steinhafen',(2,57):'Du folgst dem Klaren Fluss von der Quelle hinab nach Drudien',(57,2):'Du folgst dem Klaren Fluss an der Schlucht entlang hinauf bis zu seiner Quelle'}
for (a,b_),tx in T.items():
    for e in D['e'][a-1]:
        if e[0]==b_:e[1]=tx
for a,b_ in((2,7),(7,2)):
    for e in D['e'][a-1]:
        if e[0]==b_:e[2]=2
D['n']['2-7']=['Über das Steinmeer',0,'',D['n']['2-7'][3]];D['n']['2-57'][0]='Weg am Klaren Fluss';D['n']['2-57'][2]='Neben der Schlucht, zuletzt durch Felder.'
for a in(28,29):
    for e in D['e'][a-1]:print(a,e)
json.dump(D,open(R_+'daten_v27.json','w'),ensure_ascii=False)
for g,l in N.items():
    if isinstance(l,list):
        for i,e in enumerate(l):
            if re.search(r'(mit|bei|an) 2\b(?![.\d])|, 2\b',str(e[1])):print(g,i+1,e[1],e[2])
