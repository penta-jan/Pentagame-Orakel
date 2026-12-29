exec(open('teile.py').read().split("if __name__")[0])
import cv2
X=np.load('teile0.npz');kom,g,hs,gr,main=[X[k] for k in('kom','g','hs','gr','main')]
D=json.load(open('/home/claude/globus/daten.json'));AN={w['n']:w for w in D['w']}
vom=np.degrees(cKDTree(S[land]).query(S)[0]);kue=np.degrees(cKDTree(S[oz]).query(S)[0])
mit=lambda m:(lambda x:x/np.linalg.norm(x))(S[m].mean(0))
# Meere: etwas feiner, dazu Buchten
m=schwelle(glatt(vom,6),oz,lambda p,s:s>.80*p or p<1.4);m=klein(m,int(1.2e5/KM))
off=oz&(vom>6.);zu=np.degrees(cKDTree(S[off]).query(S)[0]);bu=oz&(zu>6.9);bl=komp(bu);u,c=np.unique(bl[bl>=0],return_counts=True)
print('Meere',[(ll(mit(m==x)),round((m==x).sum()*KM/1e6,2)) for x in np.unique(m[m>=0])]);BU=[x for x,k in zip(u,c) if k*KM>4.5e4 and ((g*0+kom==np.bincount(kom[kom>=0]).argmax())[nb[bl==x]]).any()];print('Buchten',[(ll(mit(bl==x)),round((bl==x).sum()*KM/1e3)) for x in BU])
M2=m.copy()
for x in BU:M2[bl==x]=n+x
# Gebirge
u,c=np.unique(g[g>=0],return_counts=True)
for x,k in zip(u,c):
    if k*KM<1.5e4:g[g==x]=-1
# Laender
kl=np.zeros(n,int);kl[grau]=1;kl[sand|Z['oase']|Z['salz']]=2;kl[eis]=3
for q in(1,2,3):
    s_=glatt((kl==q).astype(float),6);kl[(kl==q)&(s_<.45)]=0;kl[(kl==0)&(s_>.55)&land]=q
dKs=np.min([dg(S,P[q-1]) for q in(1,15,17,28,34)],0);kl[dKs<3]=1
SA=[(64,-122),(64,-80),(75,-146),(71,140),(63,122),(60,82),(60,20),(66,-35),(32,88),(48,105),(4,80),(-6,90),(-22,84),(-13,103),(-33,108),(-52,113),(-58,83),(-64,-108),(-60,-70),(-63,-28),(-40,8),(30,48),(1,46),(-14,45),(-27,72),(17,-10),(45,5),(20,-58),(44,-42),(33,-88),(4,-98),(-22,-103),(20,-100),(-12,-74),(-4,-34),(-30,-42),(-45,-82),(-48,-112),(-44,82),(50,130),(14,-82),(-58,45)]
sp_=[(V(3,0),1),(V(14,54),2),(V(-88,0),3),(V(82,-100),3),(V(82,60),3)];src=[]
for la,lo in SA:
    k=np.where(main&(kl==0)&~see)[0];src.append(k[np.argmin(dg(S[k],V(la,lo)))])
for p_,q in sp_:
    k=np.where(main&(kl==q))[0];src.append(k[np.argmin(dg(S[k],p_))])
kam=np.clip((hs-gr)/.3,0,1.5)*(hs>.45)+np.clip(hs-.8,0,1);fein=np.clip((glatt(h*land,5)-glatt(h*land,45))/.045,0,2.2);c_=1+9*fein+28*kam+400*can+25*((E>1.0)&(A>260))
o=main[aa]&main[bb]&(kl[aa]==kl[bb]);w_=np.linalg.norm(S[aa[o]]-S[bb[o]],axis=1)*(c_[aa[o]]+c_[bb[o]])/2
d_,pr,so=cg.dijkstra(sp.coo_matrix((w_,(aa[o],bb[o])),(n,n)).tocsr(),directed=False,indices=src,return_predecessors=True,min_only=True)
L=np.where(np.isfinite(d_),so,-1);L[~main]=-1
r=main&(L<0)
for _ in range(40):
    k=np.where(main&(L<0))[0]
    if not len(k):break
    q=L[nb[k]];L[k]=q.max(1)
for _ in range(6): # Grenzen glaetten
    q=L[nb];b=(q!=L[:,None]).sum(1)>=5;k=np.where(b&main&~eis&~grau&~sand)[0];L[k]=[np.bincount(x[x>=0]).argmax() if (x>=0).any() else -1 for x in q[k]]
# zerfallene Reste zuordnen
LL=np.full(n,-1);z=0
for x in np.unique(L[L>=0]):
    kk=komp(L==x);u,c=np.unique(kk[kk>=0],return_counts=True)
    for y,k in zip(u,c):LL[kk==y]=z;z+=1
L=klein(LL,int(1.4e5/KM));L[~main]=-1
u,c=np.unique(L[L>=0],return_counts=True);print('Laender',len(u),[(ll(mit(L==x)),round(k*KM/1e6,2)) for x,k in zip(u,c)])
np.savez('teile1.npz',L=L,M=M2,m=m,G=g,kom=kom,bl=bl,BU=np.array(BU))
