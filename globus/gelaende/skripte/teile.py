import json,math,heapq,numpy as np,collections
from scipy.spatial import cKDTree
import scipy.sparse as sp,scipy.sparse.csgraph as cg
Z=np.load('netz.npz');S,nb,h,oz,A,E,rec,can,fi=[Z[k] for k in('S','nb','h','oz','A','E','rec','can','fi')];n=len(S);t=cKDTree(S);KM=4*math.pi*2600**2/n
P=Z['P'];v_=np.load('veg.npz')['v'];see=((fi-h)>.006)&~oz;grau,sand,eis=Z['grau'],Z['sand'],Z['eis'];land=~oz
dg=lambda a,b:np.degrees(np.arccos(np.clip(a@b,-1,1)));V=lambda la,lo:np.array([math.cos(math.radians(la))*math.cos(math.radians(lo)),math.cos(math.radians(la))*math.sin(math.radians(lo)),math.sin(math.radians(la))])
ll=lambda x:(round(math.degrees(math.asin(np.clip(x[2],-1,1)))),round(math.degrees(math.atan2(x[1],x[0]))))
aa=np.repeat(np.arange(n),8);bb=nb.ravel()
def komp(m):
    o=m[aa]&m[bb];l=cg.connected_components(sp.coo_matrix((np.ones(o.sum()),(aa[o],bb[o])),(n,n)),False)[1];l=np.where(m,l,-1);return l
def glatt(x,r,m=None):
    x=x.astype(float).copy()
    for _ in range(r):
        x=.5*x+.5*(x[nb].mean(1) if m is None else (x[nb]*m[nb]).sum(1)/np.maximum(m[nb].sum(1),1))
        if m is not None:x[~m]=0
    return x
def schwelle(f,m,merge):
    # Wasserscheiden ueber Persistenz: merge(gipfel_klein, sattel) -> True heisst verschmelzen
    o=np.where(m)[0];o=o[np.argsort(-f[o])];pa=np.full(n,-1);pk={}
    def fd(i):
        while pa[i]!=i:pa[i]=pa[pa[i]];i=pa[i]
        return i
    lab=np.full(n,-1);voll=[]
    for i in o:
        r=[]
        for j in nb[i]:
            if lab[j]>=0:
                q=fd(lab[j])
                if q not in r:r.append(q)
        if not r:pa[i]=i;pk[i]=f[i];lab[i]=i;continue
        r.sort(key=lambda q:-pk[q]);lab[i]=r[0]
        for q in r[1:]:
            if merge(pk[q],f[i]):pa[q]=r[0]
    return np.array([fd(x) if x>=0 else -1 for x in lab])
def klein(l,mi,ma=None):
    # zu kleine Teile dem Nachbarn mit laengster gemeinsamer Grenze zuschlagen
    while True:
        u,c=np.unique(l[l>=0],return_counts=True);d=dict(zip(u,c));k=[x for x in u if d[x]<mi]
        if not k:return l
        k.sort(key=lambda x:d[x]);x=k[0];w=np.where(l==x)[0];q=l[nb[w]].ravel();q=q[(q>=0)&(q!=x)]
        l[w]=np.bincount(q).argmax() if len(q) else -1
if __name__=='__main__':
    out={}
    kom=komp(land);u,c=np.unique(kom[kom>=0],return_counts=True);haupt=u[np.argmax(c)];main=kom==haupt
    out['insel']=[(x,k) for x,k in sorted(zip(u,c),key=lambda y:-y[1]) if x!=haupt];print('Inseln',[(round(k*KM/1e3)) for _,k in out['insel']][:60],'kkm2')
    # Meere
    vom=np.degrees(cKDTree(S[land]).query(S)[0]);f=glatt(vom,6);m=schwelle(f,oz,lambda p,s:s>.62*p or p<1.6);m=klein(m,int(9e4/KM));u,c=np.unique(m[m>=0],return_counts=True);print('Meere',[(ll(S[m==x].mean(0)/np.linalg.norm(S[m==x].mean(0))),round(k*KM/1e6,2)) for x,k in sorted(zip(u,c),key=lambda y:-y[1])])
    # Gebirge
    hs=glatt(h*land,10);gr=glatt(h*land,160);G=main&((hs>.78)|(hs-gr>.16)&(hs>.5))&~eis&~grau;g=schwelle(hs,G,lambda p,s:p-s<.26);u,c=np.unique(g[g>=0],return_counts=True);print('Gebirge',sorted([(round(k*KM/1e3),ll(S[g==x].mean(0)/np.linalg.norm(S[g==x].mean(0)))) for x,k in zip(u,c)],reverse=True)[:45])
    np.savez('teile0.npz',kom=kom,m=m,g=g,hs=hs,gr=gr,main=main)
