# Sandmeer: Form, Oasen, unterirdische Fluesse. Schreibt sandmeer.npz und sandmeer.json
import numpy as np,json,itertools
src=open('/tmp/skizze.py').read();exec(src.split("INS={1")[0].replace("exec(open('/tmp/sand.py')","exec(open('/tmp/sand.py')"))
n3=lambda v:np.asarray(v,float)/np.linalg.norm(v,axis=-1,keepdims=True) if np.ndim(v)>1 else np.asarray(v,float)/np.linalg.norm(v)
gr_=lambda a,b:np.degrees(np.arccos(np.clip(a@b,-1,1)))
def ku(lo,la):lo,la=np.radians([lo,la]);return np.array([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)])
def bogen(a,b,q):w=np.arccos(np.clip(a@b,-1,1));return (np.sin((1-q)*w)[:,None]*a+np.sin(q*w)[:,None]*b)/np.sin(w)
# Buchten zu 2, 7 und 8, damit sie am Ufer liegen
for n,rad in((2,3.0),(7,1.6),(8,1.5)):
    T=cKDTree(S[m]);d,i=T.query(W[n]);u=S[m][i]
    for p in bogen(W[n],u,np.linspace(0,1,8)):m|=(gr_(S,p)<rad)&~oz
    m&=~(gr_(S,W[n])<.0)
    r=n3(W[n]-u);aussen=n3(W[n]+.0*r);m&=~((gr_(S,W[n])<.75)|(((S-W[n])@r>-.004)&(gr_(S,W[n])<6)))
m=glatt(m,10)>.5
seen=np.zeros(len(S),bool);seen[st]=1;fr=np.array([st])
while len(fr):
    q=np.unique(nb[fr].ravel());q=q[m[q]&~seen[q]];seen[q]=1;fr=q
m=seen
rand=np.where(m&~m[nb].all(1))[0]
# 47 ans Westufer, nahe am Aequator
R=S[rand];lo=np.degrees(np.arctan2(R[:,1],R[:,0]));la=np.degrees(np.arcsin(R[:,2]))
k=np.where((lo<-30)&(abs(la)<4))[0];k=k[np.argmin(abs(la[k]-1))];p47=R[k];innen=n3(S[m][gr_(S[m],p47)<3].mean(0));p47=n3(p47-(innen-p47)*.6);W[47]=p47
rt=cKDTree(R);tief=lambda p:np.degrees(rt.query(p)[0])
ZIEL={1:(2,11,46),15:(13,21,42),17:(18,20,45),28:(26,29,47),34:(27,36,43)};IN=list(ZIEL)
rng=np.random.default_rng(11);best=None
fest={15:(ku(-29,1),4.5),17:(ku(25,13),4.5)}
def guete(P):
    if any(tief(p)<6.5 or not m[t.query(p)[1]] for p in P.values()):return 1e9
    g=0
    for a,b in itertools.combinations(P,2):g+=40*max(0,24-gr_(P[a],P[b]))
    for a in P:
        g+=2*max(0,gr_(P[a],n3([1,0,0]))-0)*0
        if a in fest:g+=30*max(0,gr_(P[a],fest[a][0])-fest[a][1])
        for z in ZIEL[a]:
            g+=gr_(P[a],W[z])*.6
            L=bogen(P[a],W[z],np.linspace(0,1,40));L=L[m[t.query(L)[1]]]
            for b in P:
                if b!=a and len(L):g+=25*max(0,5-gr_(L,P[b]).min())
    # Kreuzungen in der Ebene (gnomonisch genuegt)
    seg=[(P[a],W[z],a) for a in P for z in ZIEL[a]]
    f=lambda p:np.array([p[1],p[2]])/max(p[0],.15)
    for (a,b,i),(c_,d_,j_) in itertools.combinations(seg,2):
        if i==j_:continue
        a2,b2,c2,d2=map(f,(a,b,c_,d_));o=lambda p,q,r:np.sign((q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]))
        if o(a2,b2,c2)!=o(a2,b2,d2) and o(c2,d2,a2)!=o(c2,d2,b2):g+=14
    return g
for v in range(14):
    P={1:ku(*rng.uniform([-30,-28],[30,10])),15:fest[15][0],17:fest[17][0],28:ku(*rng.uniform([-30,-28],[35,15])),34:ku(*rng.uniform([-30,-15],[35,20]))};g=guete(P);T_=1
    for s in range(500):
        a=IN[rng.integers(5)];Q=dict(P);Q[a]=n3(P[a]+rng.normal(size=3)*.12*(1-s/520));q=guete(Q)
        if q<g:P,g=Q,q
    if best is None or g<best[0]:best=(g,P)
g,P=best;print('Guete',round(g,1),{a:(round(float(np.degrees(np.arctan2(p[1],p[0])))),round(float(np.degrees(np.arcsin(p[2]))))) for a,p in P.items()});print([(a,b,round(gr_(P[a],P[b])*45.4/1.6)) for a,b in itertools.combinations(P,2)],'Meilen')
W.update(P)
oase=np.zeros(len(S),int)
for a,p in P.items():
    d=gr_(S,p)*(1+.10*rau);oase[d<2.15]=a
print('47 bei',np.degrees([np.arctan2(p47[1],p47[0]),np.arcsin(p47[2])]).round(1),'Hoehe',h[t.query(p47)[1]]*2000)
def weich(pts,k=120):
    pts=[n3(p) for p in pts];q=np.linspace(0,1,k);out=np.array(pts)
    from scipy.interpolate import CubicSpline
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(out,axis=0),axis=1))];return n3(CubicSpline(s,out)(np.linspace(0,s[-1],k)))
def schnitt(i):   # erster/letzter Punkt ausserhalb des Sands
    p=n3(np.array(N['F'][i-1][3]));im=m[t.query(p)[1]];return p,im
F={}
p13,i13=schnitt(13);p41,i41=schnitt(41);p40,i40=schnitt(40);p35,i35=schnitt(35)
for nme,(p,i) in dict(F13=(p13,i13),F41=(p41,i41),F40=(p40,i40),F35=(p35,i35)).items():print(nme,len(p),''.join('#' if x else '.' for x in i))
np.savez('/tmp/g/sandmeer.npz',m=m,oase=oase);json.dump({str(k):v.tolist() for k,v in W.items()},open('/tmp/g/sandmeer_P.json','w'))
