import json,re,sys,numpy as np
sys.path.insert(0,'/tmp/g')
B='/tmp/g/v31_sicher/'
xyz=lambda a,b:np.array([np.cos(np.radians(a))*np.cos(np.radians(b)),np.cos(np.radians(a))*np.sin(np.radians(b)),np.sin(np.radians(a))])
fl=lambda v:(lambda q:q/np.linalg.norm(q,axis=1)[:,None])(np.array(v,float))
D=json.load(open(B+'daten_v27.json'));N=json.load(open(B+'namen_v27.json'));O={w['n']:fl([w['p']])[0] for w in D['w']}
NEU={34:xyz(-3.1,19.7),17:xyz(10.9,23.7),1:xyz(-5.9,-6.5)};O.update(NEU)
V={k:fl(v) for k,v in D['v'].items()};SM=D['sm']
PJ=json.load(open(B+'sandmeer_P.json'));
for n in O:PJ[str(n)]=O[n].tolist()
json.dump(PJ,open('sandmeer_P.json','w'))
E=json.load(open(B+'sandwege.json'));gk=lambda a,b:fl(a+(b-a)*np.linspace(0,1,60)[:,None])
for k,b in(('1-2',O[2]),('1-11',V['1-11'][SM['1-11'][-1][1]]),('1-46',O[42])):E[k]['v']=gk(O[1],b).tolist()
json.dump(E,open('sandwege.json','w'))
import oasen as OZ
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
rng=np.random.default_rng(4);N3=rng.normal(size=(64,64,64)).astype('f4')
def nz(p,f,ok=4,o=0):
    q=0;a=1;s=0
    for i in range(ok):q=q+a*map_coordinates(N3,[(p[:,k]*f*2**i+k*31.7+(i+o)*17.3)%64 for k in range(3)],order=1,mode='grid-wrap');s+=a;a*=.5
    return q/s
Z=np.load('netz.npz');S,h,nb,oz=[Z[k] for k in('S','h','nb','oz')];M=np.load(B+'sandmeer.npz')['m'];n=len(S);o=np.zeros(n,int)
for q in(1,15,17,28,34):
    k=np.where(S@OZ.PP[q]>np.cos(np.radians(8)))[0];d,_=OZ.abstand(q,S[k],nz);o[k[d>0]]=q;print('Oase',q,(o==q).sum())
o[~M]=0;np.savez('sandmeer.npz',m=M,oase=o);m=M&(o==0);t=cKDTree(S);vg=np.load('veg.npz')['v']
dicht=lambda f,k=20:fl(np.concatenate([a+(b-a)*np.linspace(0,1,k,endpoint=False)[:,None] for a,b in zip(f[:-1],f[1:])]+[f[-1:]]))
L=lambda v:np.linalg.norm(np.diff(v,axis=0),axis=1).sum()*2600
I=np.repeat(np.arange(n),nb.shape[1]);J=nb.ravel();ok=J>=0;I,J=I[ok],J[ok];b_=(S[:,0]>-.2);ok=b_[I]&b_[J];I,J=I[ok],J[ok];dd=np.linalg.norm(S[I]-S[J],axis=1)
nahe=cKDTree(np.array([O[q] for q in(1,15,17,28,34)]))
def weg(a,b,eig=()):
    er=m|np.isin(o,eig);c=np.where(er,1.,60.);c[M&~er]=30
    rand=cKDTree(S[(o>0)&~np.isin(o,eig)]).query(S)[0];c+=np.clip(.03-rand,0,None)*60   # Abstand zu fremden Oasen
    i,j=t.query(a)[1],t.query(b)[1];_,pr=dijkstra(csr_matrix((dd*(c[I]+c[J])/2,(I,J)),shape=(n,n)),directed=False,indices=i,return_predecessors=True);l=[j]
    while pr[l[-1]]>=0:l.append(pr[l[-1]])
    g=S[l[::-1]].copy();g_=[a];i0=0;g[0]=a;g[-1]=b
    while i0<len(g)-1:
        k=len(g)-1
        while k>i0+1:
            s=fl(g[i0]+(g[k]-g[i0])*np.linspace(0,1,60)[:,None]);u=t.query(s[1:-1])[1]
            if (er[u]&(rand[u]>.012)|(np.linalg.norm(s[1:-1]-a,axis=1)<.014)|(np.linalg.norm(s[1:-1]-b,axis=1)<.014)).all():break
            k=max(i0+1,k-max(1,(k-i0)//14))
        g_.append(g[k]);i0=k
    g=np.array(g_);x0=np.r_[0,np.cumsum(np.linalg.norm(np.diff(g,axis=0),axis=1))];x=np.linspace(0,x0[-1],max(14,int(x0[-1]/.012)));g=fl(np.c_[[np.interp(x,x0,g[:,c]) for c in range(3)]].T)
    for _ in range(5):g[1:-1]=(g[:-2]+2*g[1:-1]+g[2:])/4;g=fl(g)
    g[0]=a;g[-1]=b;return g
def sm_(v,i,j):   # erster und letzter Punkt auf dem Stein
    s=m[t.query(v)[1]];k=np.where(s[i:j+1])[0]+i;return [[int(max(i,k[0]-1)),int(min(j,k[-1]+1))]]
neu={};sm={}
def setz(k,teile,vor=None,nach=None):
    v=[];i=0
    if vor is not None:v.append(vor);i=len(vor)-1
    for q in teile:v.append(q if not v else q[1:])
    j=sum(map(len,v))-1
    if nach is not None:v.append(nach[1:])
    neu[k]=np.vstack(v);sm[k]=sm_(neu[k],i,j)
c=lambda k:V[k][SM[k][-1][1]:]           # Landstueck am Ende
a=lambda k:V[k][:SM[k][0][0]+1]          # Landstueck am Anfang
setz('1-2',[weg(O[1],O[2],(1,))]);r=c('1-11');setz('1-11',[weg(O[1],r[0],(1,))],nach=r);r=c('1-46');setz('1-46',[weg(O[1],O[42],(1,))],nach=r)
r=c('17-20');setz('17-20',[weg(O[17],r[0],(17,))],nach=r)
r=c('17-45');w842=weg(O[8],O[42]);setz('17-45',[weg(O[17],O[8],(17,)),w842],nach=r)
r=c('27-34') if 0 else a('27-34');setz('27-34',[weg(O[2],O[34],(34,))],vor=r)
w=weg(O[34],O[7],(34,));old=V['34-36'];i7=int(np.argmin(np.linalg.norm(old-O[7],axis=1)));setz('34-36',[w],nach=old[i7:])
old=V['17-18'];i7=int(np.argmin(np.linalg.norm(old-O[7],axis=1)));setz('17-18',[weg(O[17],O[7],(17,))],nach=old[i7:])
r=c('34-43');setz('34-43',[weg(O[34],O[8],(34,)),weg(O[8],r[0])],nach=r)
r=c('28-29');setz('28-29',[weg(O[28],O[2],(28,))],nach=r)
r=c('8-12');setz('8-12',[weg(O[8],r[0])],nach=r)
setz('7-8',[weg(O[7],O[8])]);setz('2-7',[weg(O[2],O[7])])
r=a('13-15');setz('13-15',[weg(r[-1],O[15],(15,))],vor=r)
setz('28-47',[weg(O[28],O[47],(28,))]);r=a('26-28');setz('26-28',[weg(O[21],O[28],(28,))],vor=r)
for k in neu:print(k,'alt mi',round(L(V[k])/3.2),'neu',round(L(neu[k])/3.2),'Stein',round(L(neu[k][sm[k][0][0]:sm[k][0][1]+1])/3.2),sm[k],len(neu[k]))
np.save('auf.npy',dict(neu=neu,sm=sm,NEU=NEU),allow_pickle=True)
