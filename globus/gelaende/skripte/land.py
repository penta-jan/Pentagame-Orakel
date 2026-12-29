import json,math,ctypes,numpy as np,time,sys
from scipy.spatial import cKDTree
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import map_coordinates
L=ctypes.CDLL('./ero.so');c_=lambda a:a.ctypes.data_as(ctypes.c_void_p)
D=json.load(open('basis.json'));W=D['w'];p0=np.array([w['p'] for w in W]);p0/=np.linalg.norm(p0,axis=1)[:,None]
art=np.array([w['a'] for w in W]);SEED=int(sys.argv[1]) if len(sys.argv)>1 else 4;rng=np.random.default_rng(SEED)
nm=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True);deg=lambda a,b:np.degrees(np.arccos(np.clip(a@b,-1,1)))
FL={'Großer Strom':(38,37,39,6),'Trockenfluss':(48,44,41,9),'Eisfluss':(54,53,52,50),'Quellfluss':(19,10,25,35),'Klarer Fluss':(57,51,58,60),'Moorfluss':(23,4,32,31)}
GE={'A':[47,46,45,43,40,42],'B':[20,21,26,27,12,11],'C':[2,29,36,18,13,7]}
# --- Versetzen
def schub(v,no,ea):
    N=np.array([0,0,1.])-v*v[2];N/=max(np.linalg.norm(N),.05);E=np.cross([0,0,1.],v);E/=max(np.linalg.norm(E),.05);return nm(v+math.radians(no)*N+math.radians(ea)*E)
sys.path.insert(0,'/tmp')
from gen import permutations,nr,welt
R=sorted(permutations(range(5),3),key=nr);X=[welt(t) for t in R];Vw=np.array([x[0] for x in X],float);T=17.5+1.6*(Vw[:,1]-Vw[:,4]);J=np.array([x[7] for x in X],float);reg60=np.array([w['m'] for w in W],float)
rm={a:T[art==a].mean() for a in set(art)}
p=p0.copy();blk={'A':(5,-6),'B':(7,9),'C':(-4,5)}
for i in range(60):
    n=i+1;v=p[i];no=ea=0
    for g,m in GE.items():
        if n in m:no,ea=blk[g]
    a=art[i];st={'Vulkaninsel':8,'Küste':6,'Flusstal':3.5,'Gebirge':4,'Kessel':4,'Pass':0}[a]
    r=T[i]-rm[a];kl=np.clip(-1.0*r*np.sign(v[2]),-7,7) if a!='Pass' else 0
    p[i]=schub(v,no+rng.normal()*st*.7+kl,ea+rng.normal()*st)
for _ in range(200):
    for i in range(60):
        d=deg(p,p[i]);d[i]=99;j=d.argmin()
        if d[j]<8.5:
            u=nm(p[i]-p[j]+1e-6);p[i]=nm(p[i]+.02*u);p[j]=nm(p[j]-.02*u)
# --- Netz
n=700000;k=np.arange(n)+.5;z=1-2*k/n;ph=k*math.pi*(3-5**.5);S=np.c_[np.sqrt(1-z*z)*np.cos(ph),np.sqrt(1-z*z)*np.sin(ph),z];dx=math.sqrt(4*math.pi/n)
tr=cKDTree(S);dd,nb=tr.query(S,k=9,workers=2);K=8;nb=np.ascontiguousarray(nb[:,1:],np.int32);dd=np.ascontiguousarray(dd[:,1:],np.float32)
G=rng.normal(size=(64,64,64)).astype('f4')
def fbm(P,f0,ok,rid=False,o0=0):
    q=np.zeros(len(P),'f4');a=1;su=0
    for o in range(ok):
        c=[(P[:,i]*f0*2**o+i*31.7+(o+o0)*17.3)%64 for i in range(3)];y=map_coordinates(G,c,order=1,mode='grid-wrap')
        if rid:y=1-np.abs(y)*1.5
        q+=a*y;su+=a;a*=.5
    return q/su
wp=np.stack([fbm(S,2.6,5,o0=11+7*i) for i in range(3)],1);S2=nm(S+.17*wp)
# --- Grundform
C=[];Hc=[];q=400;kk=np.arange(q)+.5;zz=1-2*kk/q;pp=kk*math.pi*(3-5**.5);F=np.c_[np.sqrt(1-zz*zz)*np.cos(pp),np.sqrt(1-zz*zz)*np.sin(pp),zz]
ho={'Gebirge':.5,'Kessel':.42,'Pass':.45,'Küste':.09,'Vulkaninsel':-.55}
for i in range(60):
    C.append(p[i]);Hc.append(ho.get(art[i],.22))
wx=np.degrees(np.arccos(F[:,0]))
for f,a in zip(F,wx):
    d=deg(p[art!='Vulkaninsel'],f).min()
    if d>13:
        if a<98:C.append(f);Hc.append(.32)
        elif a>112:C.append(f);Hc.append(-.6 if a<135 else -.9)
base=RBFInterpolator(np.array(C),np.array(Hc),neighbors=40,kernel='linear',smoothing=.01)(S2).astype('f4')
base+=(.40*fbm(S,3.6,6,o0=3)+.10*fbm(S,13,4,o0=8))*np.clip(1.3-np.abs(base)*1.1,.35,1)
# Kammlinien
def linabst(P,a,b):
    N=np.cross(a,b);N/=np.linalg.norm(N);d=np.degrees(np.arcsin(np.clip(np.abs(P@N),0,1)));inn=((np.cross(a,P)@N)>0)&((np.cross(P,b)@N)>0);return np.where(inn,d,np.minimum(deg(P,a),deg(P,b)))
U=np.zeros(n,'f4')
for g,(m,br,hh) in {'A':(GE['A'],5.5,1.),'B':(GE['B']+[20],8,1.15),'C':(GE['C'],5,.9)}.items():
    d=np.full(n,99.);
    for a,b in zip(m[:-1],m[1:]):d=np.minimum(d,linabst(S2,p[a-1],p[b-1]))
    U=np.maximum(U,hh*np.exp(-(d/br)**2))
U*=np.clip(.75+.55*fbm(S,7,4,True,o0=5),.25,1.5);U=np.where(base>0,U,U*.0);UI=np.zeros(n,'f4')
# Inseln
for i in np.where(art=='Vulkaninsel')[0]:
    d=deg(S,p[i])*(1+.45*fbm(S,8,4,o0=i));r=rng.uniform(3.2,5.2);UI=np.maximum(UI,.007*np.exp(-(d/(.5*r))**2));base=np.maximum(base,.75-1.0*(d/r)**.8);
    if rng.random()<.7:
        for _ in range(2):
            e=schub(p[i],rng.normal()*5,rng.normal()*7);d=deg(S,e)*(1+.5*fbm(S,9,4,o0=i+3));UI=np.maximum(UI,.004*np.exp(-(d/1.)**2));base=np.maximum(base,.4-.75*(d/1.8))
# Kulissenstellen halten
for i in range(60):
    if art[i] in('Küste','Vulkaninsel'):continue
    d=deg(S,p[i]);z_=np.exp(-(d/3.5)**2);base+=z_*np.maximum(0,.16-base[tr.query(p[i])[1]])
# --- Regenfeld
lr=np.log(reg60);rg=np.exp(RBFInterpolator(p,lr,kernel='linear',smoothing=.3)(S)).astype('f4')
# --- Hauptfluesse vorzeichnen
def weg(c,a,b):
    o=np.zeros(20000,np.int32);m=L.weg(n,K,c_(nb),c_(dd),c_(c),int(a),int(b),c_(o),20000);return o[:m][::-1]
ix=lambda v:int(tr.query(v)[1])
meer=(base<0)
# nur das zusammenhaengende Meer
import scipy.sparse as sp,scipy.sparse.csgraph as cg
def ozean(h):
    m=h<0;r=np.repeat(np.arange(n),K);c=nb.ravel();o=m[r]&m[c];l=cg.connected_components(sp.coo_matrix((np.ones(o.sum()),(r[o],c[o])),(n,n)),False)[1];return l==l[ix([-1,0,0])]
oz=ozean(base);base[(base<0)&~oz]=.02
wz=np.exp(1.6*fbm(S,14,4,o0=9)).astype('f4');stem={}
h=base+.25*U
belegt=np.zeros(n,'f4')
for f,(a,b,c,de) in FL.items():
    g=[g for g,m in GE.items() if art[a-1] and min(deg(p[[x-1 for x in m]],p[a-1]))==min(min(deg(p[[x-1 for x in mm]],p[a-1])) for mm in GE.values())][0]
    qu=min(GE[g],key=lambda x:deg(p[x-1],p[a-1]));start=nm(.45*p[qu-1]+.55*p[a-1]);start=ix(start)
    kosten=(wz*(1+5*np.clip(h-.15,0,2))+belegt*60+np.where(oz,50,0)).astype('f4')
    see=np.where(oz)[0];mu=see[np.argmax(S[see]@nm(.7*p[de-1]+.3*p[c-1]))]
    w=np.concatenate([weg(kosten,start,ix(p[a-1])),weg(kosten,ix(p[a-1]),ix(p[b-1]))[1:],weg(kosten,ix(p[b-1]),ix(p[c-1]))[1:]])
    k2=np.where(oz,1,kosten*2).astype('f4');w=np.concatenate([w,weg(k2,ix(p[c-1]),mu)[1:]]);e=np.where(oz[w])[0];w=w[:e[0]] if len(e) else w
    stem[f]=w;t2=cKDTree(S[w]);d,_=t2.query(S,distance_upper_bound=.35);belegt=np.maximum(belegt,np.exp(-(np.degrees(np.minimum(d,1))/2.5)**2)).astype('f4')
stb={}
for f,w in stem.items():
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(S[w],axis=0),axis=1))];d/=d[-1];t2=cKDTree(S[w]);dd2,j=t2.query(S,distance_upper_bound=.045);o=np.where(dd2<.045)[0]
    stb[f]=(w,(1-d)**1.4,o,np.degrees(dd2[o]),j[o])
def ritzen(h,hq,breit=1.):
    for f,(w,e,o,x,j) in stb.items():
        b=e*min(hq,h[w[0]])+.0055+.004*e;h[o]=np.minimum(h[o],b[j]+(.05*x+.16*x**2.2)*(.25+1.3*e[j])*(x>.01))
    return h
h=ritzen(h,.36)
h=np.where(oz,base,np.maximum(h,.003)).astype('f4')
# Kessel
KE=[i for i in range(60) if art[i]=='Kessel']
# --- Erosion
t0=time.time();u=(U*(.0075+.004*fbm(S,18,4,o0=2))+np.where(oz,0,.0007+UI)).astype('f4');rr=(rg/1500).astype('f4');m8=oz.astype(np.uint8)
fi=np.zeros(n,'f4');rec=np.zeros(n,np.int32);dr=np.zeros(n,'f4');od=np.zeros(n,np.int32);A=np.zeros(n,'f4')
def flut():L.fluss(n,K,c_(nb),c_(dd),c_(h),c_(m8),c_(rr),c_(fi),c_(rec),c_(dr),c_(od),c_(A))
for q in range(7):
    h=np.ascontiguousarray(h,np.float32);L.ero(n,K,c_(nb),c_(dd),c_(h),c_(m8),c_(rr),c_(u),12,ctypes.c_float(.034),ctypes.c_float(.03),ctypes.c_float(dx));flut();h=np.where(oz,h,h+.35*(fi-h)).astype('f4');h=ritzen(h,.5)
print('Erosion',round(time.time()-t0),'s, Hoehe max',h.max(),np.quantile(h[U>.3],[.1,.5,.9]))
# Meeresspiegel hebt sich: ertrunkene Taeler
tief=cKDTree(S[oz]).query(S)[0]>math.radians(2.5);h-=.0045;h=np.where(tief&(h<.0015),.0015,h);oz=ozean(h);
for i in KE:
    d=deg(S,p[i])*(1+.18*fbm(S,20,3,o0=i));s=h[ix(p[i])];s=max(s,.3);r=1.9
    h=np.where(d<r,s-.33+.05*fbm(S,30,3),np.where(d<r+.9,np.maximum(h,s+.16*(1-(d-r)/.9)),h))
m8=oz.astype(np.uint8)
def teile(m):
    a=np.repeat(np.arange(n),K);b=nb.ravel();o=m[a]&m[b];return cg.connected_components(sp.coo_matrix((np.ones(o.sum()),(a[o],b[o])),(n,n)),False)[1]
for f,(w,*_) in stb.items():
    v=np.minimum.accumulate(h[w]);h[w]=np.where(oz[w],h[w],v-np.arange(len(w))*2e-6)
h=np.ascontiguousarray(h,np.float32);flut()
mulden=[(q,2.6,.8,.035) for q in(3,5,22,49,56) for _ in range(3)]+[(16,3,.6,.03),(6,3,.6,.03),(31,3,.6,.03)]
for q,ab_,ra,ti in mulden:
    w_=rng.uniform(0,6.28);e=schub(p[q-1],ab_*math.cos(w_)*1.3,ab_*math.sin(w_)*1.3);d=deg(S,e)*(1+.5*fbm(S,12,3,o0=q));h=np.where(oz,h,h-ti*np.exp(-(d/ra)**2))
bg=nm(p[19]+p[20]+p[26]+p[11]+p[25]);d=deg(S,bg)*(1+.5*fbm(S,9,4,o0=2));h=np.where(oz,h,h-.16*np.exp(-(d/2.6)**4));h=np.where(oz,h,np.maximum(h,.0005))
h=np.ascontiguousarray(h,np.float32);flut();see=(fi-h>.006)&~oz;l=teile(see);an=np.bincount(l,minlength=l.max()+1);nahsee=np.zeros(n,bool)
for q in(3,5,22,49,56):nahsee|=deg(S,p[q-1])<9
kein=see&((an[l]>2600)|(an[l]<12)|((an[l]>250)&(rng.random(l.max()+1)[l]<.6)&~nahsee));h=np.where(kein,fi,h)
kern=np.zeros(n,bool)
for i in KE+[7]:kern|=deg(S,p[i])<3.2
h=np.where(see&kern&~kein,fi,h);h=np.ascontiguousarray(h,np.float32);flut()
# --- Kulissen anlegen
kueste=(~oz)&oz[nb].any(1);sk=np.where(kueste)[0];tk=cKDTree(S[sk]);gr=~np.isin(np.arange(n),sk)
lab=cg.connected_components(sp.coo_matrix((np.ones(((~oz)[np.repeat(np.arange(n),K)]&(~oz)[nb.ravel()]).sum()),(np.repeat(np.arange(n),K)[(~oz)[np.repeat(np.arange(n),K)]&(~oz)[nb.ravel()]],nb.ravel()[(~oz)[np.repeat(np.arange(n),K)]&(~oz)[nb.ravel()]])),(n,n)),False)[1];haupt=lab[ix(p[7])]
skh=sk[lab[sk]==haupt];tkh=cKDTree(S[skh]);lauf={}
for f in FL:
    w=stb[f][0];e=np.where(oz[w])[0];lauf[f]=[int(x) for x in(w[:e[0]+1] if len(e) else w)]
    A[lauf[f]]=np.maximum.accumulate(A[lauf[f]])
inv=None;o2=np.argsort(rec);rs=rec[o2]
def hoch(i):
    a,b=np.searchsorted(rs,[i,i+1]);c=[x for x in o2[a:b] if x!=i];return c
P=p.copy();fest={};delta=[v[3] for v in FL.values()]
for f,(a,b,c,de) in FL.items():
    w=np.array(lauf[f]);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(S[w],axis=0),axis=1))];mx=d[-1]
    pos=[int(np.argmin(deg(S[w],p[x-1]))) for x in(a,b,c)];fr=[d[q]/mx for q in pos];print(f,'Laenge Grad',round(math.degrees(mx),1),[round(x,2) for x in fr],[round(float(deg(S[w],p[x-1]).min()),1) for x in(a,b,c)],'Muendung-Delta',round(float(deg(S[w[-1]],p[de-1])),1))
    fr=[min(max(fr[0],.18),.4),min(max(fr[1],.45),.66),min(max(fr[2],.72),.88)]
    for x,q in zip((a,b,c),fr):P[x-1]=S[w[np.searchsorted(d,q*mx)]]
    ge=[P[q-1] for q in delta if q!=de and fest.get(q)];c0=np.abs(deg(S[skh],S[w[-1]])-4.6)+.15*deg(S[skh],p[de-1]);P[de-1]=S[skh[np.argmin(c0)]];fest[de]=1
for i in [i for i in range(60) if art[i]=='Küste' and i+1 not in delta]:
    c0=deg(S[skh],p[i])
    for q in fest:c0=c0+4*np.maximum(0,8-deg(S[skh],P[q-1]))
    P[i]=S[skh[np.argmin(c0)]];fest[i+1]=1
for i in np.where(art=='Gebirge')[0]:
    d=deg(S,p[i]);o=np.where((d<2.2)&(h>.12))[0];P[i]=S[o[np.argmin(h[o]+.03*d[o])]] if len(o) else p[i]
np.savez('netz.npz',S=S,nb=nb,dd=dd,h=h,fi=fi,oz=oz,A=A,rec=rec,rg=rg,P=P,p=p,U=U,lab=lab,haupt=haupt,T=T,J=J,reg60=reg60);json.dump(lauf,open('lauf.json','w'))
print('Land %',round(100*(~oz).mean()),'Kulissen verschoben (Grad)',round(float(np.degrees(np.arccos(np.clip((P*p0).sum(1),-1,1))).mean()),1),'min Abstand',round(min(np.sort(deg(P,P[i]))[1] for i in range(60)),1))
