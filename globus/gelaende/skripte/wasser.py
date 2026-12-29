import json,math,numpy as np
from scipy.spatial import cKDTree
Z=np.load('netz.npz');K=np.load('klima.npz');S,h,oz,A,rec,fi,rg=[Z[k] for k in('S','h','oz','A','rec','fi','rg')];n=len(S)
R=1300.;zelle=4*math.pi*R*R/n   # halbierter Mond
Q,Tm,Rn=K['Q'],K['Tm'],K['Rn'];tq=cKDTree(Q);d,ii=tq.query(S,k=5);w=1/(d+.01);w/=w.sum(1,keepdims=True);T=(Tm[:,ii]*w).sum(-1)-13*np.maximum(h,0)
form=(Rn[:,ii]*w).sum(-1)+4;form/=form.sum(0);RS=form*rg
sn=np.zeros(n);ab=np.zeros((12,n))
for _ in range(4):
    for q in range(12):
        fr=np.clip((1-T[q])/4,0,1);sn+=RS[q]*fr;me=np.minimum(sn,np.maximum(T[q],0)*70);sn-=me;zu=RS[q]*(1-fr)+me;pet=np.clip(6*(T[q]+3),0,None);ab[q]=np.maximum(zu-pet*(1-np.exp(-zu/np.maximum(pet,1))),.12*zu)
ab=.55*ab+.45*(.5*ab.mean(0)+.25*np.roll(ab,1,0)+.25*np.roll(ab,2,0));ab*=np.where(T<-6,.35,1)
F=np.where(oz,0,ab*zelle*1e3)/(30.4*86400);kn=np.where(~oz)[0];o=kn[np.argsort(-fi[kn])]
E=np.zeros(n);E[kn]=zelle
for i in o:
    r=rec[i]
    if r!=i:F[:,r]+=F[:,i];E[r]+=E[i]
np.savez('wasser.npz',F=F.astype('f4'),E=E.astype('f4'),T=T.astype('f4'))
print('Gesamtabfluss ins Meer',F.mean(0)[oz].sum(),'Verhaeltnis Abfluss/Regen',(ab.sum(0)[kn]).mean()/rg[kn].mean())
