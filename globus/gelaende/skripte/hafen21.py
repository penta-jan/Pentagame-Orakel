import json,numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
Z=np.load('netz.npz');S,h,nb,oz=Z['S'],Z['h'],Z['nb'],Z['oz'];A=np.load('wasser3.npz')['G'].mean(0);sm=np.load('sandmeer.npz');m=sm['m']&(sm['oase']==0);vg=np.load('veg.npz')['v'];t=cKDTree(S);n=len(S);print(nb.shape)
D=json.load(open('v28_sicher/daten_v27.json'));V={k:(lambda q:q/np.linalg.norm(q,axis=1)[:,None])(np.array(v,float)) for k,v in D['v'].items()}
L=lambda v:np.linalg.norm(np.diff(v,axis=0),axis=1).sum()*2600
print({k:(round(L(V[k])),) for k in('15-21','19-21','21-26','26-28','20-21')})
F=np.array(json.load(open('v28_sicher/namen_v27.json'))['F'][39][3]);F/=np.linalg.norm(F,axis=1)[:,None]
q=V['15-21'];i=next(i for i in range(20,len(q)) if not m[t.query(q[i])[1]]);print('Rand bei',i,D['sm']['15-21'],np.degrees(np.arcsin(q[i][2])))
dF=cKDTree((lambda f:np.concatenate([a+(b_-a)*np.linspace(0,1,40)[:,None] for a,b_ in zip(f[:-1],f[1:])]))(F));e=F[-1] if m[cKDTree(S[m]).query(F[-1])[1]] is not None and cKDTree(S[m]).query(F[-1])[0]<cKDTree(S[m]).query(F[0])[0] else F[0]
ka=np.where((np.linalg.norm(S-e,axis=1)<.03)&~m&~oz&(S[:,2]<e[2]+.002))[0];dd_=dF.query(S[ka])[0];ka=ka[dd_>.0035];P=S[ka[np.argmin(np.linalg.norm(S[ka]-e,axis=1)+1.0*cKDTree(S[m]).query(S[ka])[0])]]
print('P21',np.degrees([np.arcsin(P[2]),np.arctan2(P[1],P[0])]),'zum Fall mi',np.linalg.norm(e-P)*808,'zum Steinmeer mi',cKDTree(S[m]).query(P)[0]*808,vg[t.query(P)[1]],h[t.query(P)[1]]*2000)
KO=np.array([3.2,2,1.45,1.45,1.45,2.2,1.5,1,1,1.3,2,4,.9,1.6,1.3,1.3])
b=S@P>np.cos(np.radians(42));id_=np.where(b)[0];neu=-np.ones(n,int);neu[id_]=np.arange(len(id_))
c0=KO[np.clip(vg,0,15)].copy();c0[m]=9;c0[oz]=400
W=cKDTree(np.vstack([np.concatenate([a+(b_-a)*np.linspace(0,1,10)[:,None] for a,b_ in zip(V[k][:-1],V[k][1:])]) for k in('15-21','19-21','19-20','20-21','21-26','26-28')]))
flu=np.vstack([(lambda f:np.concatenate([a+(b_-a)*np.linspace(0,1,20)[:,None] for a,b_ in zip(f[:-1],f[1:])]))(np.array(f[3])) for f in json.load(open('v28_sicher/namen_v27.json'))['F'] if len(f[3])>2 and f[2]=='Großer Strom']);df=cKDTree(flu/np.linalg.norm(flu,axis=1)[:,None]).query(S)[0]
c0[(df<.006)]+=60
c0[(W.query(S)[0]<.006)&~m]*=.72
I=np.repeat(id_,nb.shape[1]);J=nb[id_].ravel();ok=(J>=0);I,J=I[ok],J[ok];ok=b[J];I,J=I[ok],J[ok]
d=np.linalg.norm(S[I]-S[J],axis=1);st=np.abs(h[I]-h[J])*2/(d*2600+1e-9)  # Steigung km/km
w=d*(c0[I]+c0[J])/2*(1+14*st);G=csr_matrix((w,(neu[I],neu[J])),shape=(len(id_),)*2)
s=neu[t.query(P)[1]];di,pr=dijkstra(G,directed=False,indices=s,return_predecessors=True)
R={}
for z in(19,20,26):
    p=np.array(D['w'][z-1]['p'],float);p/=np.linalg.norm(p);k=neu[t.query(p)[1]];l=[k]
    while pr[l[-1]]>=0:l.append(pr[l[-1]])
    g=S[id_[l[::-1]]];
    for _ in range(3):g[1:-1]=(g[:-2]+2*g[1:-1]+g[2:])/4;g/=np.linalg.norm(g,axis=1)[:,None]
    st_=max(1,len(g)//75);g=np.vstack([g[:-1][::st_],p]);g[0]=P;R[z]=g;print(z,len(g),'km',round(L(g)),'mi',round(L(g)/2/1.609),[(round(float(np.degrees(np.arcsin(x[2])))),round(float(np.degrees(np.arctan2(x[1],x[0]))))) for x in g[::8]])
np.save('hafen21.npy',dict(P=P,R=R,i=i),allow_pickle=True)
