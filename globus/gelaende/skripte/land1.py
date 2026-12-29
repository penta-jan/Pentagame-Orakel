import json,re,numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
B='v34_sicher/';D=json.load(open(B+'daten_v27.json'));N=json.load(open(B+'namen_v27.json'));Z=np.load('netz.npz');S,h,nb,oz=[Z[k] for k in('S','h','nb','oz')];z=np.load('sandmeer.npz');M=z['m'];m=M&(z['oase']==0);vg=np.load('veg.npz')['v'];t=cKDTree(S);n=len(S)
fl=lambda v:(lambda q:q/np.linalg.norm(q,axis=1)[:,None])(np.array(v,float))
V={k:fl(v) for k,v in D['v'].items()};SM=D['sm'];mi=808
dicht=lambda f,k=20:fl(np.concatenate([a+(b-a)*np.linspace(0,1,k,endpoint=False)[:,None] for a,b in zip(f[:-1],f[1:])]+[f[-1:]]))
def lage(i,west):
    F=dicht(fl(N['F'][i][3]));tm=cKDTree(S[m]);e=F[0] if tm.query(F[0])[0]<tm.query(F[-1])[0] else F[-1];d=cKDTree(F).query(S)[0]
    k=np.where((np.linalg.norm(S-e,axis=1)<.035)&~M&~oz&(d>.003))[0];o=np.cross([0,0,1.],e);o/=np.linalg.norm(o);k=k[((S[k]-e)@o<-.002) if west else ((S[k]-e)@o>.002)]
    q=k[np.argmin(np.linalg.norm(S[k]-e,axis=1)+1.5*tm.query(S[k])[0])];print('Ende',np.degrees([np.arcsin(e[2]),np.arctan2(e[1],e[0])]).round(1),'Ort',np.degrees([np.arcsin(S[q][2]),np.arctan2(S[q][1],S[q][0])]).round(1),'zum Ende mi',np.linalg.norm(S[q]-e)*mi,'zum Stein mi',tm.query(S[q])[0]*mi,'veg',vg[q],'h',h[q]*2000);return S[q],e

KO=np.array([3.2,2,1.45,1.45,1.45,2.2,1.5,1,1,1.3,2,4,.9,1.6,1.3,1.3])
F_=np.vstack([dicht(fl(f[3])) for f in N['F'] if len(f[3])>2 and f[2] in('Klarer Fluss','Großer Strom','Quellenfluss','Trockenfluss','Nordfluss')]);df=cKDTree(F_).query(S)[0]
Rs=np.vstack([dicht(fl(f[3])) for f in N['C'] if 'Riss' in f[1]]);dr=cKDTree(Rs).query(S)[0]
W=cKDTree(np.vstack([dicht(V[k],10) for k in('2-57','2-29','27-34','29-57','28-29')])).query(S)[0]
I=np.repeat(np.arange(n),nb.shape[1]);J=nb.ravel();ok=J>=0;I,J=I[ok],J[ok];b=S[:,0]>-.1;ok=b[I]&b[J];I,J=I[ok],J[ok];dd=np.linalg.norm(S[I]-S[J],axis=1);st=np.abs(h[I]-h[J])*2/(dd*2600+1e-9)
def netz(art):
    if art=='stein':c=np.where(m,1.,60.);c[M&~m]=25;c+=np.where(dr<.02,30,0)+(~M&False);w=dd*(c[I]+c[J])/2
    elif art=='kanu':c=np.where(vg==11,1.,4.);c[M]=80;c[oz]=400;w=dd*(c[I]+c[J])/2
    else:
        c=KO[np.clip(vg,0,15)].copy();c[M]=6;c[oz]=400;c[df<.005]+=60;c[(W<.006)&~M]*=.72;w=dd*(c[I]+c[J])/2*(1+14*st)
    return csr_matrix((w,(I,J)),shape=(n,n))
G={}
def weg(a,b,art,schritt=None):
    if art not in G:G[art]=netz(art)
    i,j=t.query(a)[1],t.query(b)[1];di,pr=dijkstra(G[art],directed=False,indices=i,return_predecessors=True);l=[j]
    while pr[l[-1]]>=0:l.append(pr[l[-1]])
    g=S[l[::-1]].copy();q=40 if art=='stein' else 3
    if art=='stein':      # Gitterzickzack zu Geraden glaetten, solange der Stein frei bleibt
        g_=[g[0]];i0=0
        while i0<len(g)-1:
            k=len(g)-1
            while k>i0+1:
                s=fl(g[i0]+(g[k]-g[i0])*np.linspace(0,1,40)[:,None]);u=t.query(s[2:-2])[1]
                if (m[u]|(np.linalg.norm(s[2:-2]-a,axis=1)<.012)|(np.linalg.norm(s[2:-2]-b,axis=1)<.012)).all() and dr[u].min()>.012:break
                k=max(i0+1,k-max(1,(k-i0)//12))
            g_.append(g[k]);i0=k
        g=np.array(g_);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(g,axis=0),axis=1))];x=np.linspace(0,L[-1],max(12,int(L[-1]/.014)));g=fl(np.c_[[np.interp(x,L,g[:,c]) for c in range(3)]].T);q=4
    for _ in range(q):g[1:-1]=(g[:-2]+2*g[1:-1]+g[2:])/4;g=fl(g)
    if art!='stein':
        s=max(1,len(g)//70);g=np.vstack([g[:-1][::s],g[-1:]])
    g[0]=a;g[-1]=b;return g
L=lambda v:np.linalg.norm(np.diff(v,axis=0),axis=1).sum()*2600

if __name__=='__main__':
    O={i+1:fl([w['p']])[0] for i,w in enumerate(D['w'])}
    see=(np.load('netz.npz')['see'] if 'see' in np.load('netz.npz').files else None);print(np.load('netz.npz').files,np.unique(vg,return_counts=True))
    VN=['eis','tundra','regenw','trop','laub','urw','trocken','savanne','steppe','wueste','bergw','sumpf','kultur','lava','sand','salz','x','y','z']
    def mess(k,v):
        q=dicht(v,8);u=t.query(q)[1];l=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1)]*2600*.5/1.6;tot={}
        for a_,b_ in zip(np.where(oz[u],99,vg[u]),l):tot[int(a_)]=round(tot.get(int(a_),0)+float(b_))
        print(k,'mi',round(l.sum()),'hmax',round(h[u].max()*2000),'veg',tot)
    from itertools import product
    aus={}
    for nm,a,b_,arts in(('47-48',47,48,((1.3,6,3),(1.6,9,3),(2,14,3))),('26-27',26,27,((2,14,6),(2,10,12),(2,8,25)))):
        mess(nm+' alt',V[nm]);g_=fl(O[a]+(O[b_]-O[a])*np.linspace(0,1,60)[:,None]);mess(nm+' Luftlinie',g_)
        for bw,sf,ei in arts:
            c=KO[np.clip(vg,0,15)].copy();c[10 if False else 0]=c[0];c[vg==10]=bw;c[vg==0]=ei;c[M]=8;c[oz]=400;c[df<.004]+=30
            G[(bw,sf,ei)]=csr_matrix((dd*(c[I]+c[J])/2*(1+sf*st),(I,J)),shape=(n,n));v=weg(O[a],O[b_],(bw,sf,ei));mess(f'{nm} {bw,sf,ei}',v);aus[nm,(bw,sf,ei)]=v
    np.save('land1.npy',aus,allow_pickle=True)
