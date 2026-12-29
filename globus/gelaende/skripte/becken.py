import numpy as np,json,math
import scipy.sparse as sp,scipy.sparse.csgraph as cg
from scipy.spatial import cKDTree
Z=np.load('netz.npz');S,nb,oz,h=[Z[k] for k in('S','nb','oz','h')];n,K=nb.shape;fe=np.load('sperre.npz')['fels'];D=json.load(open('neu.json'));P=np.array([w['p'] for w in D['w']]);t=cKDTree(S);a=np.repeat(np.arange(n),K);b=nb.ravel()
def teile(m):
    o=m[a]&m[b];return cg.connected_components(sp.coo_matrix((np.ones(o.sum()),(a[o],b[o])),(n,n)),False)[1]
m=(~oz)&~fe;br=np.degrees(cKDTree(S[fe]).query(S)[0])
lo,la=(800-800)/1600*2*math.pi,0
c=lambda x,y:np.array([math.cos((.5-y/800)*math.pi)*math.cos((x/1600-.5)*2*math.pi),math.cos((.5-y/800)*math.pi)*math.sin((x/1600-.5)*2*math.pi),math.sin((.5-y/800)*math.pi)])
q=t.query(c(830,620))[1];ref=t.query(P[7])[1]
for w in(0,.2,.4,.6,.8,1.,1.5):
    l=teile(m&(br>w));g=l==l[q];print('halbe Breite',w,'Becken mit Aussen verbunden',l[q]==l[ref],'Flaeche %',round(g.sum()/(~oz).sum()*100,1),'Kulissen',[i+1 for i in range(60) if g[t.query(P[i])[1]]] if l[q]!=l[ref] else '')
