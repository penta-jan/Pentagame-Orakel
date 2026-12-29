import json,math,numpy as np
from scipy.spatial import cKDTree
Z=np.load('netz.npz');K=np.load('klima.npz');S,h,oz,rec,fi,rg=[Z[k].copy() for k in('S','h','oz','rec','fi','rg')];n=len(S);R=1300.;zelle=4*math.pi*R*R/n
Q,Tm,Rn=K['Q'],K['Tm'],K['Rn'];tq=cKDTree(Q);d,ii=tq.query(S,k=5);w=1/(d+.01);w/=w.sum(1,keepdims=True);T=(Tm[:,ii]*w).sum(-1)-13*np.maximum(h,0)
form=(Rn[:,ii]*w).sum(-1)+4;form/=form.sum(0);RS=form*rg;sn=np.zeros(n);ab=np.zeros((12,n))
for _ in range(4):
    for q in range(12):
        fr=np.clip((1-T[q])/4,0,1);sn+=RS[q]*fr;me=np.minimum(sn,np.maximum(T[q],0)*70);sn-=me;zu=RS[q]*(1-fr)+me;pet=np.clip(6*(T[q]+3),0,None);ab[q]=np.maximum(zu-pet*(1-np.exp(-zu/np.maximum(pet,1))),.12*zu)
ab=.55*ab+.45*(.5*ab.mean(0)+.25*np.roll(ab,1,0)+.25*np.roll(ab,2,0));ab*=np.where(T<-6,.35,1)
F=np.where(oz,0,ab*zelle*1e3)/(30.4*86400)
fl=np.load('fl.npz');W={int(k)+1:fl[k] for k in fl.files};N=json.load(open('/home/claude/globus/namen.json'))
print(sorted(W)[-1],len(N['F']))
# gezeichnete Laeufe (Karte) sind massgeblich: Punktfolge -> naechste Zellen, Richtung aus Text: erster Punkt = Muendung?
t=cKDTree(S);B={}
for i,f in enumerate(N['F']):
    P=np.array(f[3]);P/=np.linalg.norm(P,axis=1)[:,None]
    D=[]
    for a,b in zip(P,P[1:]):
        m=max(2,int(np.linalg.norm(b-a)/.002));
        for u in np.linspace(0,1,m,endpoint=False):
            v=a*(1-u)+b*u;D.append(v/np.linalg.norm(v))
    D.append(P[-1]);c=t.query(np.array(D))[1];q=[c[0]]
    for x in c[1:]:
        if x!=q[-1]:q.append(x)
    B[i+1]=(np.array(q),P)
hh=lambda c:h[c]
ZU={2:1,5:6,7:8,9:11,10:11,11:13,12:10,14:41,15:41,16:15,24:25,27:40,28:30,29:30,31:32,33:34,34:35,35:37,36:37,40:25,13:40,41:40,8:35}
ENDE={1,3,4,6,17,18,19,20,21,22,23,25,26,30,32,37,38,39}
# Richtung: Muendungsende liegt am Zielfluss bzw. am Meer
to=cKDTree(S[oz]);erst={}
def dist(p,j):return np.linalg.norm(S[B[j][0]]-p,axis=1).min()
for i,(c,P) in B.items():
    a,b=S[c[0]],S[c[-1]]
    if i in ZU and i not in(13,41,8):v=dist(a,ZU[i])<=dist(b,ZU[i])
    elif i in(6,18,30,17):v=h[c[0]]<=h[c[-1]]
    elif i in(13,41,8):v=h[c[0]]<=h[c[-1]]
    else:v=to.query(a)[0]<=to.query(b)[0]
    if not v:B[i]=(c[::-1],P[::-1]);print('gedreht F',i)
ord_=[];lvl={}
def tief(i):return 0 if i not in ZU else 1+tief(ZU[i])
fest=np.zeros(n,bool);besitz={}
for i in sorted(B,key=tief):
    c=[]
    roh=list(B[i][0]);ein=[];
    for x in roh:           # Schleifen in der gezeichneten Linie herausschneiden
        if x in ein:ein=ein[:ein.index(x)+1]
        else:ein.append(x)
    for x in ein:
        if fest[x]:  # schon Teil eines groesseren Flusses: dort muendet er
            if len(c)==0:continue
            else:continue
        c.append(x)
    if i in ZU:
        j=ZU[i];cj=B[j][0]
        ziel=cj[-1] if i in(13,41,8) else cj[np.linalg.norm(S[cj]-S[c[0]],axis=1).argmin()]
        rec[c[0]]=ziel
    else:rec[c[0]]=c[0]
    for a,b in zip(c,c[1:]):rec[b]=a
    for x in c:fest[x]=True;besitz[x]=i
    B[i]=(np.array(c),B[i][1])
sm=np.load('sandmeer.npz')['m'];qs=np.array([B[40][0][-1],B[35][0][-1]]);frei=np.where(sm&~fest&~oz)[0]
rec[frei]=qs[np.linalg.norm(S[frei][:,None]-S[qs][None],axis=2).argmin(1)]
import collections
# Zellen, die auf einen Fluss treffen, bleiben; Kreise ausserhalb aufloesen: Kreiszelle an den naechsten Fluss
fz=np.where(fest)[0];tf=cKDTree(S[fz])
def kreise():
    grad=np.zeros(n,int);k=np.arange(n);g=rec!=k;np.add.at(grad,rec[g],1);s=collections.deque(np.where(grad==0)[0]);z=np.zeros(n,bool)
    while s:
        i=s.popleft();z[i]=True;r=rec[i]
        if r!=i:
            grad[r]-=1
            if grad[r]==0:s.append(r)
    ws=0
    for i in np.where(~z&(grad>0))[0]:
        a=i;ges=set()
        while a not in ges and rec[a]!=a:ges.add(a);a=rec[a]
        if rec[a]!=a:
            zy=[a];b=rec[a]
            while b!=a:zy.append(b);b=rec[b]
            off=[x for x in zy if not fest[x]] 
            if off:x=off[0];rec[x]=fz[tf.query(S[x])[1]];ws+=1
            else:print('Kreis auf Fluss',[besitz[x] for x in zy][:9]);
            return True
    return False
while kreise():
    pass
def summe(X):
    X=X.copy();grad=np.zeros(n,int);k=np.arange(n);g=rec!=k;np.add.at(grad,rec[g],1);s=collections.deque(np.where(grad==0)[0]);z=0
    while s:
        i=s.popleft();z+=1;r=rec[i]
        if r!=i:
            X[:,r]+=X[:,i];grad[r]-=1
            if grad[r]==0:s.append(r)
    print('nicht abgearbeitet (Kreise):',n-z,'davon auf Fluessen',int((grad[list(besitz)]>0).sum()));return X
G=summe(F);np.savez('wasser3.npz',G=G.astype('f4'));M=G.mean(0)
import pickle;pickle.dump((B,ZU),open('wasser3.pkl','wb'))
print('Steinmeer-Sickerwasser',F.mean(0)[frei].sum())
for i in sorted(B):
    c=B[i][0];print('F%d %-22s'%(i,N['F'][i-1][2]),'Muendung..Quelle',[round(float(M[k])) for k in c[np.linspace(0,len(c)-1,9).astype(int)]],'Hoehe m',[round(float(h[k])*2000) for k in c[np.linspace(0,len(c)-1,6).astype(int)]])
