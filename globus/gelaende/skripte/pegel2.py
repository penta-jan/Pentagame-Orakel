# Abfluss je Monat an den Flussorten, mit dem heutigen Gelände. Aufruf aus globus/gelaende: python3 skripte/pegel2.py
import json,math,numpy as np,sys
sys.path.insert(0,'.')
from scipy.spatial import cKDTree
from gelaende import lade
Z=lade();K=np.load('klima.npz');S,h,oz,rec,fi,rg=[Z[k] for k in('S','h','oz','rec','fi','rg')];n=len(S);sm=Z['steinmeer']
W=json.load(open('../../daten/atlas/de/grundlage/daten_v27.json'))['w'];P={w['n']:np.array(w['p'])/np.linalg.norm(w['p']) for w in W};N={w['n']:w['t'] for w in W}
R=2600.*.5;zelle=4*math.pi*R*R/n
Q,Tm,Rn=K['Q'],K['Tm'],K['Rn'];d,ii=cKDTree(Q).query(S,k=5);w=1/(d+.01);w/=w.sum(1,keepdims=True);T=(Tm[:,ii]*w).sum(-1)-13*np.maximum(h,0)
form=(Rn[:,ii]*w).sum(-1)+4;form/=form.sum(0);RS=form*rg
sn=np.zeros(n);ab=np.zeros((12,n))
for _ in range(4):
    for q in range(12):
        fr=np.clip((1-T[q])/4,0,1);sn+=RS[q]*fr;me=np.minimum(sn,np.maximum(T[q],0)*70);sn-=me;zu=RS[q]*(1-fr)+me;pet=np.clip(6*(T[q]+3),0,None);ab[q]=np.maximum(zu-pet*(1-np.exp(-zu/np.maximum(pet,1))),.12*zu)
ab=.55*ab+.45*(.5*ab.mean(0)+.25*np.roll(ab,1,0)+.25*np.roll(ab,2,0));ab*=np.where(T<-6,.35,1)
F=np.where(oz,0,ab*zelle*1e3)/(30.4*86400);kn=np.where(~oz)[0];o=kn[np.argsort(-fi[kn])]
for i in o:
    if rec[i]!=i:F[:,rec[i]]+=F[:,i]
t=cKDTree(S);M=['F1','F2','F3','S1','S2','S3','H1','H2','H3','W1','W2','W3']
print('Monate ab Tagundnachtgleiche Nordfrühling')
for k in (40,42,8,15,21,19,10,25,35,2,57,51,58,60,48,44,41,9,43,38,37,39,6,23,4,32,31,54,53,52,49,26,22,7,18,3):
    j=np.array(t.query_ball_point(P[k],.03));j=j[~oz[j]];i=j[np.argmax(F[:,j].mean(0))];x=F[:,i];m=x.mean()
    print(k,N[k],round(m),'m3/s |',[int(round(v/m*100)) for v in x],'| Eis',[a+1 for a in range(12) if T[a,i]<-3],'max',M[int(x.argmax())])
