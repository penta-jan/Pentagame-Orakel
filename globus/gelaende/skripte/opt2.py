import json,time,sys
src=open('wege.py').read();src=src.replace("./ero.so","./ero2.so").replace('netz11.npz','netz.npz').replace('lauf11.json','lauf.json')
kopf=src[:src.index("ix=lambda i")];a_=kopf.index("a0=su()");b_=kopf.index("rng=np.random.default_rng(5)");exec(kopf[:a_]+kopf[b_:])
FL={'Großer Strom':(38,37,39,6),'Trockenfluss':(48,44,41,9),'Eisfluss':(54,53,52,50),'Quellfluss':(19,10,25,35),'Klarer Fluss':(57,51,58,60),'Moorfluss':(23,4,32,31)}
m_=130000;k=np.arange(m_)+.5;z=1-2*k/m_;ph=k*math.pi*(3-5**.5);Q=np.c_[np.sqrt(1-z*z)*np.cos(ph),np.sqrt(1-z*z)*np.sin(ph),z];tq=cKDTree(Q);d2,n2=tq.query(Q,k=9,workers=2);n2=np.ascontiguousarray(n2[:,1:],np.int32);d2=np.ascontiguousarray(d2[:,1:],np.float32)
fj=tr.query(Q)[1];cl,cb=[c[fj].astype('f4') for c in(land,bis)];ozq=oz[fj]
P=np.array(P);P00=P.copy();EE=[tuple(e) for e in TO['E'] if 'Kessel' not in(art[e[0]-1],art[e[1]-1])];boot=[ 'Vulkaninsel' in(art[a-1],art[b-1]) for a,b in EE];ne=len(EE)
inc=[[i for i,e in enumerate(EE) if q+1 in e] for q in range(60)];nachb=[[j for j in range(ne) if set(EE[i])&set(EE[j])] for i in range(ne)]
buf=np.zeros(20000,np.int32)
def fern(q,r=2.4):return tq.query_ball_point(P[q],math.radians(r)*.9999)
nahk=[fern(q) for q in range(60)]
cnt=np.zeros(m_,'f4')
def route(i,PP,nk,cn):
    a,b=EE[i];c=(cb if boot[i] else cl)+13*np.minimum(cn,2)
    for q in range(60):
        if q+1 not in(a,b):c[nk[q]]+=22
    s=int(tq.query(PP[a-1])[1]);t=int(tq.query(PP[b-1])[1]);m=L.weg(m_,8,c_(n2),c_(d2),c_(c),s,t,c_(buf),20000);w=buf[:m][::-1].copy();v=Q[w].copy();v[0]=PP[a-1];v[-1]=PP[b-1]
    for _ in range(2):v[1:-1]=(v[:-2]+2*v[1:-1]+v[2:])/4
    v[0]=PP[a-1];v[-1]=PP[b-1];l=float(np.degrees(np.linalg.norm(np.diff(v,axis=0),axis=1).sum()));ce=np.unique(np.r_[w,n2[w].ravel()]);return np.ascontiguousarray(v),l,ce
kz=lambda u,v:L.kreuz(c_(u),len(u),c_(v),len(v))
W=[None]*ne
def ohne(i,ex=()):
    c=cnt.copy()
    for j in set(nachb[i])|set(ex):
        if W[j] is not None:c[W[j][2]]-=1
    return np.maximum(c,0)
def setz(i,w):
    if W[i] is not None:cnt[W[i][2]]-=1
    W[i]=w;cnt[w[2]]+=1
def zahl():return [(i,j,kz(W[i][0],W[j][0])) for i in range(ne) for j in range(i) if j not in nachb[i] and kz(W[i][0],W[j][0])]
for i in np.argsort([deg(P[a-1],P[b-1]) for a,b in EE]):setz(i,route(i,P,nahk,np.zeros(m_,'f4')*0))
print('Start (kuerzeste Wege)',len(zahl()),flush=True)
for r in range(3):
    for i in range(ne):setz(i,route(i,P,nahk,ohne(i)))
    print('ausweichen',len(zahl()),round(sum(w[1] for w in W)),flush=True)
sk=np.where(~oz&oz[nb].any(1)&(Z['lab']==Z['haupt']))[0];sk=sk[::3];gebz=np.where((Z['U']>.35)&~oz)[0][::15];rng=np.random.default_rng(int(sys.argv[1]) if len(sys.argv)>1 else 1)
delta={v[3]:f for f,v in FL.items()};fluss={q:(f,i) for f,v in FL.items() for i,q in enumerate(v[:3])}
def cand(q):
    n_=q+1
    if art[q]=='Küste':
        r=10 if n_ not in delta else 8;c=S[sk[deg(S[sk],P00[q])<r]]
        if n_ in delta:mu=S[lauf[delta[n_]][-1]];c=c[deg(c,mu)<11]
    elif art[q]=='Flusstal':
        w=np.array(lauf[fluss[n_][0]]);c=S[w[deg(S[w],P00[q])<5]]
    elif art[q]=='Gebirge':
        c=S[gebz[deg(S[gebz],P00[q])<9]]
    elif art[q]=='Vulkaninsel' or n_==8:return None
    else:return None
    if not len(c):return None
    c=c[rng.permutation(len(c))[:7]];o=np.delete(P,q,0);return [x for x in c if deg(o,x).min()>=5]
t0=time.time();runde=0;LIM=float(sys.argv[2]) if len(sys.argv)>2 else 480
def krz(i,w,ers={}):return sum(kz(w[0],(ers.get(j) or W[j])[0]) for j in range(ne) if j not in nachb[i])
beste=None
def merke():
    global beste
    z=len(zahl());g=z*15+.12*sum(w[1] for w in W)
    if beste is None or g<beste[0]:beste=(g,z,P.copy(),list(W),list(nahk),cnt.copy())
    return z
TA=[(3,16),(5,22),(49,56),(43,45),(20,21),(40,42),(46,47),(2,29),(27,12),(26,21),(7,13),(18,36)]
while time.time()-t0<LIM:
    TT=6*(1-(time.time()-t0)/LIM)**1.5+.3
    if runde%25==24:
        merke();a,b=TA[rng.integers(len(TA))];sich=(P.copy(),list(W),list(nahk),cnt.copy());iv=sorted(set(inc[a-1])|set(inc[b-1]))
        va=sum(krz(i,W[i])*15+W[i][1]*.12 for i in iv);P[[a-1,b-1]]=P[[b-1,a-1]];nahk[a-1],nahk[b-1]=nahk[b-1],nahk[a-1]
        for _ in range(2):
            for i in iv:setz(i,route(i,P,nahk,ohne(i)))
        vn=sum(krz(i,W[i])*15+W[i][1]*.12 for i in iv)
        if vn>va and rng.random()>math.exp(-(vn-va)/(2*TT)):P,W,nahk,cnt=sich
        runde+=1;continue
    X_=collections.Counter()
    for i,j,c in zahl():
        for e in(i,j):
            for q in EE[e]:X_[q-1]+=1
            for u in EE[e]:
                for e3 in inc[u-1]:
                    for q in EE[e3]:X_[q-1]+=.1
    if not X_:break
    ql=[q for q,_ in X_.items()];pr=np.array([X_[q] for q in ql]);q=ql[rng.choice(len(ql),p=pr/pr.sum())];c=cand(q);runde+=1
    if not c:
        for i in inc[q]:
            w=route(i,P,nahk,ohne(i))
            if krz(i,w)*15+w[1]*.12<krz(i,W[i])*15+W[i][1]*.12:setz(i,w)
        continue
    alt=sum(krz(i,W[i])*15+W[i][1]*.12 for i in inc[q])+.2*deg(P[q],P00[q]);bst=None
    for x in c:
        PP=P.copy();PP[q]=x;nk=list(nahk);nk[q]=tq.query_ball_point(x,math.radians(2.4));neu={i:route(i,PP,nk,ohne(i,inc[q])) for i in inc[q]}
        # fremde Wege, die jetzt durch die Kulisse liefen, zaehlen als Kreuzung
        stoer=sum((np.degrees(np.linalg.norm(W[j][0]-x,axis=1)).min()<2.) for j in range(ne) if j not in inc[q])
        v=sum(krz(i,w)*15+w[1]*.12 for i,w in neu.items())+.2*deg(x,P00[q])+12*stoer
        if bst is None or v<bst[0]:bst=(v,x,neu,nk)
    if bst[0]<alt-.05 or rng.random()<math.exp(-(bst[0]-alt)/TT):
        P[q]=bst[1];nahk=bst[3]
        for i,w in bst[2].items():setz(i,w)
    if runde%600==0:print(runde,round(time.time()-t0),merke(),beste[1],flush=True)
merke();_,_,P,W,nahk,cnt=beste;z_=zahl();print('Ende',len(z_),[(EE[i],EE[j]) for i,j,_ in z_],'verschoben',[(q+1,round(float(deg(P[q],P00[q])),1)) for q in range(60) if deg(P[q],P00[q])>.5])
np.savez(f'opt{sys.argv[1]}.npz',P=P);import pickle;pickle.dump({EE[i]:W[i][0] for i in range(ne)},open(f'optw{sys.argv[1]}.pkl','wb'))
