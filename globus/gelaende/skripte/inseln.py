import json,math,ctypes,numpy as np,sys
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
import scipy.sparse as sp,scipy.sparse.csgraph as cg
Z=dict(np.load('netz_v15.npz'));S,h,oz,A,rec,fi,nb,dd,E,rg=[Z[k] for k in('S','h','oz','A','rec','fi','nb','dd','E','rg')];n,K=nb.shape;t=cKDTree(S);h=h.copy();oz0=oz.copy()
D=json.load(open('dat_v15.json'));P=np.array([w['p'] for w in D['w']]);art=[w['a'] for w in D['w']]
V=lambda la,lo:np.array([math.cos(math.radians(la))*math.cos(math.radians(lo)),math.cos(math.radians(la))*math.sin(math.radians(lo)),math.sin(math.radians(la))]);dg=lambda a,b:np.degrees(np.arccos(np.clip(a@b,-1,1)))
G=np.random.default_rng(31).normal(size=(64,64,64)).astype('f4')
def fbm(f0,ok,o0=0,P_=S):
    q=np.zeros(len(P_),'f4');a=1;s=0
    for o in range(ok):q+=a*map_coordinates(G,[(P_[:,i]*f0*2**o+i*31.7+(o+o0)*17.3)%64 for i in range(3)],order=1,mode='grid-wrap');s+=a;a*=.55
    return q/s
# alte Inseln versenken
lab=cg.connected_components(sp.coo_matrix((np.ones(((~oz)[np.repeat(np.arange(n),K)]&(~oz)[nb.ravel()]).sum()),(np.repeat(np.arange(n),K)[(~oz)[np.repeat(np.arange(n),K)]&(~oz)[nb.ravel()]],nb.ravel()[(~oz)[np.repeat(np.arange(n),K)]&(~oz)[nb.ravel()]])),(n,n)),False)[1]
haupt=lab[t.query(P[1])[1]];alt=(~oz)&(lab!=haupt)&(S[:,0]<-.05);h[alt]=-.3;oz[alt]=True
wp=np.stack([fbm(6,4,3+5*i) for i in range(3)],1);Sw=S+.085*wp;Sw/=np.linalg.norm(Sw,axis=1)[:,None]
def zug(pts):
    d=np.full(n,99.);u=np.zeros(n);q=[V(*p) for p in pts];L=0;ls=[0]
    for a,b in zip(q[:-1],q[1:]):ls.append(ls[-1]+float(dg(a,b)))
    for i,(a,b) in enumerate(zip(q[:-1],q[1:])):
        for f in np.linspace(0,1,24):
            c=a*(1-f)+b*f;c/=np.linalg.norm(c);e=dg(Sw,c);m=e<d;d[m]=e[m];u[m]=(ls[i]+f*(ls[i+1]-ls[i]))/ls[-1]
    return d,u
f=np.full(n,-9.);U=np.zeros(n)
def insel(d,w,hoch=1.,rau=.5):
    global f,U
    x=1-d/w+rau*fbm(17,5,int(np.mean(w)*7)%23);f=np.maximum(f,x);U=np.maximum(U,hoch*np.clip(x,0,1.2)*np.exp(-(d/(.42*w))**2))
# 1 lange Insel wie Honshu: 24 im Norden, 14 im Sueden, Querriegel dazwischen
d,u=zug([(41,-146),(33,-150),(24,-157),(13,-156),(4,-158),(-6,-165)]);insel(d,3.1+1.7*np.sin(np.pi*np.clip(u*1.05,0,1))**.6+.5*np.sin(9*u),1.)
U=np.maximum(U,1.35*np.exp(-((u-.60)/.075)**2)*(1-d/5.2>-.15)*np.clip(1.25-d/4.8,0,1))
# 2 England mit Irland: 59
d,u=zug([(16,150),(9,152),(2,148)]);insel(d,4.6-1.6*u,.75,.62);d,u=zug([(9,163),(5,165)]);insel(d,2.7,.5,.55)
# 3 Inselkette: 33
for i,(p,w) in enumerate([((41,131),1.1),((42.5,136),1.8),((45,142.5),3.3),((44,150),2.3),((41,157),1.6),((37,163),2.),((32.5,168),1.2),((28,171.5),1.5)]):insel(dg(Sw,V(*p)),w,.8,.45)
# 4 Neuseeland: 55
d,u=zug([(-31,146),(-36,142),(-41,140)]);insel(d,2.9,1.1,.5);d,u=zug([(-46,137),(-51,133),(-56,126)]);insel(d,3.1,1.3,.5)
# 5 Ringinsel (versunkener Krater): 30
c=V(-48,-150);r=dg(Sw,c);e=np.cross([0,0,1.],c);e/=np.linalg.norm(e);g=np.cross(c,e);wi=np.degrees(np.arctan2(S@g,S@e))
br=1.75+.75*np.sin(np.radians(wi*2+40));luecke=np.minimum(np.abs((wi-20+180)%360-180)/14,1.)*np.minimum(np.abs((wi+118+180)%360-180)/9,1.)
insel(np.abs(r-5.6)/np.maximum(luecke,.05),br,.9,.42);insel(r*1.0,1.0,.5,.4)
# 6 Mittelozeanische Kette und kleiner Ring
for i,(p,w) in enumerate([((-18,177),1.3),((-23,-179),1.9),((-28,-175),1.2),((-33,-172),.9),((-13,172),.8),((62,-172),2.1),((60,-164),1.2),((-24,-128),1.2),((-20,-133),.8)]):insel(dg(Sw,V(*p)),w,.6,.45)
r=dg(Sw,V(22,-176));insel(np.abs(r-3.3),.75,.4,.6)
fern=np.degrees(cKDTree(S[~oz]).query(S)[0]);neu=(f>.18)&oz&(fern>2.2)&(np.abs(S[:,2])<.95);print('Inselzellen',neu.sum(),'km2',neu.sum()*121)
tief=oz&~neu;h[tief]=np.where(f[tief]>-1.6,np.maximum(h[tief],-.035-.20*(.18-f[tief])),h[tief]);h[neu]=.02+.12*(f[neu]-.18);oz=oz&~neu
L=ctypes.CDLL('./ero2.so');c_=lambda a:a.ctypes.data_as(ctypes.c_void_p);rr=(rg/1500).astype('f4');m8=oz.astype(np.uint8);dx=math.sqrt(4*math.pi/n);dd=np.ascontiguousarray(dd,np.float32);nb=np.ascontiguousarray(nb,np.int32)
hh=np.ascontiguousarray(np.where(neu|oz,h,.3),np.float32);u_=np.where(neu,(.0016+.0105*U*(1+.5*fbm(40,3,2))),0).astype('f4')
L.ero(n,K,c_(nb),c_(dd),c_(hh),c_(m8),c_(np.ascontiguousarray(rr)),c_(u_),75,ctypes.c_float(.030),ctypes.c_float(.03),ctypes.c_float(dx))
F=np.zeros(n,'f4');Rc=np.zeros(n,np.int32);dr=np.zeros(n,'f4');od=np.zeros(n,np.int32);AA=np.zeros(n,'f4');L.fluss(n,K,c_(nb),c_(dd),c_(hh),c_(m8),c_(np.ascontiguousarray(rr)),c_(F),c_(Rc),c_(dr),c_(od),c_(AA))
h[neu]=np.maximum(hh[neu],.006);fi=fi.copy();fi[neu]=np.maximum(h[neu],np.minimum(F[neu],h[neu]+.004));rec=rec.copy();rec[neu]=Rc[neu];A=A.copy();A[neu]=AA[neu]*3.2;A[alt&~neu]=0;E=E.copy();E[neu]=AA[neu]*121/1e6
print('Hoehen',np.quantile(h[neu],[.5,.9,.99]).round(2))
# Haefen
sh=np.where(neu&oz[nb].any(1))[0];lab2=cg.connected_components(sp.coo_matrix((np.ones((neu[np.repeat(np.arange(n),K)]&neu[nb.ravel()]).sum()),(np.repeat(np.arange(n),K)[neu[np.repeat(np.arange(n),K)]&neu[nb.ravel()]],nb.ravel()[neu[np.repeat(np.arange(n),K)]&neu[nb.ravel()]])),(n,n)),False)[1]
gr=np.bincount(lab2[neu],minlength=lab2.max()+1);sh=sh[gr[lab2[sh]]>150]
ziel={24:V(33,-144),14:V(1,-153),59:V(4,142),33:V(47,137),55:V(-41,134),30:V(-45,-144)};info={}
for q,z in ziel.items():
    s_=sh[np.argsort(dg(S[sh],z)-.35*np.log(A[sh]+1))][0];P[q-1]=S[s_];print(q,'Insel km2',gr[lab2[s_]]*121,'Lage',round(math.degrees(math.asin(S[s_][2]))),round(math.degrees(math.atan2(S[s_][1],S[s_][0]))),'Gruppe',lab2[s_]);D['w'][q-1]['p']=[float(x) for x in S[s_]]
Z.update(h=h,oz=oz,A=A,rec=rec,fi=fi,E=E,nb=nb,insel=neu);np.savez('netz.npz',**Z);json.dump(D,open('dat_v16.json','w'))
