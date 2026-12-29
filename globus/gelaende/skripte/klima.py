import sys,json,math,numpy as np,scipy.sparse as sp,scipy.sparse.linalg as sl
from scipy.spatial import cKDTree
Z=np.load('netz.npz');S,h,oz,A,rec,fi=[Z[k] for k in('S','h','oz','A','rec','fi')];n=len(S);lauf=json.load(open('lauf.json'));D=json.load(open('/home/claude/globus/daten.json'));P=np.array([w['p'] for w in D['w']]);dg=lambda a,b:np.degrees(np.arccos(np.clip(a@b,-1,1)))
R=2600.;ZKM=float(sys.argv[1]);zelle=4*math.pi*R*R/n
# --- Netz fuer das Klima
m=24000;k=np.arange(m)+.5;z=1-2*k/m;ph=k*math.pi*(3-5**.5);Q=np.c_[np.sqrt(1-z*z)*np.cos(ph),np.sqrt(1-z*z)*np.sin(ph),z];tq=cKDTree(Q);dd,nb=tq.query(Q,k=7);nb=nb[:,1:];dd=dd[:,1:]
zu=tq.query(S)[1];cnt=np.bincount(zu,minlength=m);H=np.bincount(zu,np.where(oz,0,np.maximum(h,0)),m)/cnt;land=np.bincount(zu,~oz,m)/cnt
lat=np.arcsin(z);i=np.repeat(np.arange(m),6);j=nb.ravel()
W=sp.csr_matrix((np.ones(6*m),(i,j)),(m,m));W=(W+W.T)/2;Lp=(W-sp.diags(np.asarray(W.sum(1)).ravel()))*(4/6)/np.mean(dd**2)
def grad(f):
    # kleinste Quadrate in der Tangentialebene
    return np.einsum('mij,mj->mi',Gi,((f[nb]-f[:,None])[:,:,None]*dv).sum(1))
dv=Q[nb]-Q[:,None];dv-=(dv@Q[:,:,None])*Q[:,None]
Gi=np.linalg.pinv(np.einsum('mki,mkj->mij',dv,dv))
def glatt(f,r):
    for _ in range(r):f=.5*f+.5*(W@f)/np.asarray(W.sum(1)).ravel()
    return f
eps=math.radians(25);mon=12;st=4;dt=365.25*86400/(mon*st);TA=[]
def einstr(t):
    d=math.asin(math.sin(eps)*math.sin(2*math.pi*t));x=np.clip(-np.tan(lat)*math.tan(d),-1,1);H0=np.arccos(x);return 1361/math.pi*(H0*np.sin(lat)*math.sin(d)+np.cos(lat)*math.cos(d)*np.sin(H0))
C=2.1e8*(1-land)+2.2e7*land;B=2.1;Dk=.85
lu=sl.splu(sp.csc_matrix(sp.diags(C/dt+B)-Dk*Lp))
Af=205.;T=np.full(m,15.)
for lauf_ in range(5):
    for jahr in range(14):
        Tm=np.zeros((mon,m))
        for s in range(mon*st):
            t=(s+.5)/(mon*st);hoe=T-6.5*ZKM*H;al=.30+.0*lat+.10*land*np.clip((dg(Q,np.array([1,0,0.]))<60),0,1)*0+.25*np.clip((-2-hoe)/8,0,1)
            T=lu.solve(C/dt*T+einstr(t)*(1-al)-Af);Tm[s//st]+=T/st
    g=Tm.mean();print('Mittel auf Meereshoehe',round(g,1),'A',round(Af,1));Af+=(g-18.)*B*(.55 if lauf_ else .3)
Tb=Tm-6.5*ZKM*H
# --- Wind und Regen
Rn=np.zeros((mon,m));UU=[]
KQ=float(sys.argv[5]);rotw=math.radians(35);TR,CO,OR=[float(x) for x in sys.argv[2:5]]
for q in range(mon):
    Ts=glatt(Tm[q],22);g=grad(Ts);u=g.copy();cr=np.cross(Q,g);w=np.sign(z)*np.minimum(np.abs(z)*3,1)*rotw
    u=g*np.cos(w)[:,None]-cr*np.sin(w)[:,None]
    u*=5.5/np.sqrt((u**2).sum(1).mean());UU.append(u)
    sek=86400.;uu=u*sek/(R*1000) # Radiant je Tag
    f=np.einsum('mkj,mj->mk',dv/np.maximum(dd[:,:,None],1e-9),uu)/dd*.62  # Ausstrom zu Nachbarn
    f=np.maximum(f,0);div=(np.bincount(j,(f).ravel(),m)-f.sum(1))
    hg=grad(glatt(H,1));auf=np.maximum(0,(uu*hg).sum(1))*ZKM
    ab=np.maximum(0,-(uu*hg).sum(1))*ZKM
    rate=TR*np.clip(1+glatt(div,3)*CO,.25,4)+auf*OR;rate*=np.exp(-ab*.5)*np.exp(np.clip(-.05*(Tm[q]-4*ZKM*glatt(H,1)-18),-.6,1.6))
    Mx=sp.csr_matrix((-f.ravel(),(j,i)),(m,m))+sp.diags(f.sum(1)+rate)-KQ*Lp
    Ew=4.2*np.exp(.055*(Tm[q]-18))*(1-land)*np.clip((Tm[q]+4)/5,.03,1);p=np.zeros(m)
    lu2=sl.splu(sp.csc_matrix(Mx))
    for _ in range(9):
        qv=lu2.solve(Ew+land*np.minimum(.72*p,4.5*np.exp(.055*(Tb[q]-18))));p=rate*np.maximum(qv,0)
    Rn[q]=p*30.4
JR=Rn.sum(0);print('Regen Mittel Land',round((JR*land).sum()/land.sum()),'Meer',round((JR*(1-land)).sum()/(1-land).sum()))
# --- Kulissen
qi=tq.query(P)[1];hn=cKDTree(S).query(P)[1];hP=np.where(oz[hn],0,np.maximum(h[hn],0));TP=Tm[:,qi]-6.5*ZKM*hP
def nah(F):
    d,ii=tq.query(P,k=7);w=1/(d+.012);return (F[...,ii]*w).sum(-1)/w.sum(-1)
RP=nah(Rn);TP=nah(Tm)-6.5*ZKM*hP
Tw=Z['T'];Rw=Z['reg60'];kr=lambda a,b:np.corrcoef(a,b)[0,1]
print('Korrelation Temperatur mit Wu Xing',round(kr(TP.mean(0),Tw),2),'Regen (log)',round(kr(np.log(RP.sum(0)),np.log(Rw)),2))
art=[w['a'] for w in D['w']]
for q in range(60):print(q+1,D['w'][q]['t'],art[q],'Lat',round(math.degrees(math.asin(P[q,2]))),'WuXing',round(Tw[q]),int(Rw[q]),'| Modell',round(TP[:,q].mean()),'(',round(TP[:,q].min()),round(TP[:,q].max()),')',round(RP[:,q].sum()),'nass',int(RP[:,q].argmax())+1,'trocken',int(RP[:,q].argmin())+1)
np.savez('klima.npz',Q=Q,Tm=Tm,Rn=Rn,TP=TP,RP=RP,H=H,land=land,U=np.array(UU))
# --- Fluesse
def strom(w):return float(np.degrees(np.linalg.norm(np.diff(S[w],axis=0),axis=1)).sum())*math.pi/180*R
kn=np.where(~oz)[0];ordn=kn[np.argsort(-fi[kn])]
RS=Rn[:,zu];Ts_=Tm[:,zu]-6.5*ZKM*np.maximum(h,0)
snow=np.zeros(n);ab_=np.zeros((12,n))
for jahr in range(3):
    for q in range(12):
        fr=np.clip((1.-Ts_[q])/4,0,1);snow+=RS[q]*fr;mel=np.minimum(snow,np.maximum(Ts_[q],0)*95);snow-=mel;ab_[q]=np.maximum(RS[q]*(1-fr)+mel-np.clip(9*(Ts_[q]+2),0,None)*.55*np.minimum(1,(RS[q]+mel)/110),.10*(RS[q]*(1-fr)+mel))
Fl=ab_*zelle*1e3 # m3 je Monat
F=np.where(oz,0,Fl);
for i_ in ordn:
    r=rec[i_]
    if r!=i_:F[:,r]+=F[:,i_]
FQ=F/(30.4*86400);np.save('abfluss.npy',FQ.astype('f4'))
# laengster Zulauf
lg=np.zeros(n)
dr=np.linalg.norm(S-S[rec],axis=1)*R
for i_ in ordn:
    r=rec[i_]
    if r!=i_:lg[r]=max(lg[r],lg[i_]+dr[i_])
ein=np.zeros(n);ein[~oz]=zelle
for i_ in ordn:
    r=rec[i_]
    if r!=i_:ein[r]+=ein[i_]
for f,w in lauf.items():
    e=[x for x in w if not oz[x]][-1];i_=max(w[-6:-1],key=lambda x:FQ[:,x].mean())
    print(f,'Lauf',round(strom(w)),'km, laengster Zulauf',round(lg[i_]),'km, Einzug Mio km2',round(ein[i_]/1e6,2),'Abfluss m3/s',round(FQ[:,i_].mean()),'Monate',[round(float(x)) for x in FQ[:,i_]])
mu=np.where((~oz)&oz[rec])[0];mu=mu[np.argsort(-ein[mu])][:14];print('groesste Muendungen',[(round(ein[x]/1e6,2),round(lg[x]),round(FQ[:,x].mean()),int(np.argmin(dg(P,S[x])))+1,round(float(dg(P,S[x]).min()),1)) for x in mu]);print('Landflaeche Mio km2',round(zelle*(~oz).sum()/1e6,1))
