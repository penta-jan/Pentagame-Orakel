import json,numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
Z=np.load('netz.npz');S,h,nb=Z['S'],Z['h'],Z['nb'];n=len(S)
D=json.load(open('/home/claude/reise/daten_v27.json'));fl=lambda v:(lambda q:q/np.linalg.norm(q,axis=1)[:,None])(np.array(v,float))
O={w['n']:fl([w['p']])[0] for w in D['w']}
P=[(14,33),(24,59)]
sea=h<0;land=cKDTree(S[~sea]);la=np.degrees(np.arcsin(S[:,2]))
c=np.where(sea,1.,400.);dl=np.zeros(n);dl[sea]=land.query(S[sea])[0];c[sea]+=np.clip(.03-dl[sea],0,None)*45
c+=np.clip(abs(la)-66,0,None)*.15
I=np.repeat(np.arange(n),nb.shape[1]);J=nb.ravel();ok=J>=0;I,J=I[ok],J[ok];G=csr_matrix((np.linalg.norm(S[I]-S[J],axis=1)*(c[I]+c[J])/2,(I,J)),shape=(n,n))
t=cKDTree(S);L=lambda v:np.linalg.norm(np.diff(v,axis=0),axis=1).sum()*2600
gk=lambda a,b,k=30:fl(a+(b-a)*np.linspace(0,1,k)[:,None])
def kosten(v):
    q=np.concatenate([gk(a,b,8)[:-1] for a,b in zip(v[:-1],v[1:])]);return c[t.query(q)[1]]
out={}
for a,b in P:
    i,j=t.query(O[a])[1],t.query(O[b])[1];_,pr=dijkstra(G,directed=False,indices=i,return_predecessors=True);l=[j]
    while pr[l[-1]]>=0:l.append(pr[l[-1]])
    g=S[l[::-1]].copy();g[0]=O[a];g[-1]=O[b]
    # Kurven glaetten, Enden fest, nur wo es im Wasser bleibt
    m=max(30,int(L(g)/28));s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(g,axis=0),axis=1))];q=np.linspace(0,s[-1],m);v=fl(np.c_[[np.interp(q,s,g[:,k]) for k in range(3)]].T)
    for _ in range(400):
        w=v.copy();w[1:-1]=fl(.5*v[1:-1]+.25*(v[:-2]+v[2:]));ci=c[t.query(w)[1]];gut=ci<=np.maximum(c[t.query(v)[1]],1.35);v[gut]=w[gut]
    ld=(~sea[t.query(v)[1]]);print(a,b,round(L(v)),'Punkte',m,'an Land',np.where(ld)[0].tolist()[:12],'maxbreite',round(abs(np.degrees(np.arcsin(v[:,2]))).max()))
    out[f'{a}-{b}']=[[round(float(x),4) for x in p] for p in v]
json.dump(out,open('handel_neu.json','w'))
