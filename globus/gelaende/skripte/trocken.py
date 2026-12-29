import json,numpy as np
from scipy.spatial import cKDTree
Z=dict(np.load('netz_v17.npz'));S,h,oz,A,rec,fi,rg,can,E,nb=[Z[k] for k in('S','h','oz','A','rec','fi','rg','can','E','nb')];A=A.copy();n=len(S)
v=np.load('veg.npz')['wild'];see=((fi-h)>.006)&~oz;hs=h*~oz
for _ in range(10):hs=.5*hs+.5*hs[nb].mean(1)
t=cKDTree(S);ds=np.degrees(cKDTree(S[see]).query(S)[0])
steppe=(v==8)|((v==7)&(rg<700))
dry=(np.isin(v,[9,13,14,15])|steppe)&~oz&~Z['oase']|Z['oase']
quelle=(~dry)&~oz|(hs>.80)|see|(can&(E>1.2))
# Quellgebiet muss mehr als ein Fleck sein: Umgebung ueberwiegend feucht
q=quelle.astype(float)
for _ in range(25):q=.5*q+.5*q[nb].mean(1)
quelle=(q>.5)&quelle|see|(can&(E>1.2))
FL=(A>260)&~oz;alt=FL.copy()
while True:
    zu=np.zeros(n,int);k=np.where(FL&(rec!=np.arange(n)))[0];np.add.at(zu,rec[k],1);kopf=FL&(zu==0)&~quelle
    if not kopf.any():break
    FL&=~kopf
weg=alt&~FL;A[weg]=np.minimum(A[weg],200);print('entfernt',weg.sum(),'von',alt.sum())
D=json.load(open('/home/claude/globus/daten.json'));riv=cKDTree(S[FL|see]);l=json.load(open('lauf.json'));print('Laeufe beruehrt',{k:int(weg[[i for i in x if not oz[i]]].sum()) for k,x in l.items()})
dR=np.degrees(riv.query(S)[0]);UF=json.load(open('ufer.json'));neu=dict(UF)
for k,p in D['v'].items():
    d=np.degrees(riv.query(np.array(p))[0])
    if k in UF:
        x=float((dR[t.query(np.array(p))[1]]<1.3).mean());neu[k]=min(UF[k],x)
        if (UF[k]>.35)!=(neu[k]>.35):print('Uferstrasse faellt weg',k)
    if 'lussfahrt' in D['n'][k][0] and (d>.8).mean()>.15:print('Boot ohne Fluss',k,(d>.8).mean())
for w in D['w']:
    if 'Fluss' in str(w.get('j')) and dR[t.query(w['p'])[1]]>1:print('Kulisse ohne Fluss',w['n'])
json.dump(neu,open('ufer.json','w'));Z['A']=A;np.savez('netz.npz',**Z)
