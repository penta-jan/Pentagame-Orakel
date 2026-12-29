import json,math,numpy as np
from scipy.spatial import cKDTree
import scipy.sparse as sp,scipy.sparse.csgraph as cg
Z=dict(np.load('netz_v13.npz'));S,h,oz,A,rec,fi,nb,E=[Z[k] for k in('S','h','oz','A','rec','fi','nb','E')];h=h.copy();fi=fi.copy();n,K=nb.shape;t=cKDTree(S)
D=json.load(open('dat_v12.json'));P=np.array([w['p'] for w in D['w']]);dg=lambda a,b:np.degrees(np.arccos(np.clip(a@b,-1,1)));vv=lambda la,lo:np.array([math.cos(math.radians(la))*math.cos(math.radians(lo)),math.cos(math.radians(la))*math.sin(math.radians(lo)),math.sin(math.radians(la))])
rng=np.random.default_rng(5);km=4*math.pi*2600**2/n
def welle(c,a,o):
    e=np.cross([0,0,1.],c);e/=np.linalg.norm(e);u=np.cross(c,e);w=np.arctan2(S@u,S@e);return 1+a*(np.sin(3*w+o)+.6*np.sin(5*w+2*o)+.4*np.sin(8*w+3*o))
c=vv(-49.5,6);d=dg(S,c)*welle(c,.07,1.)
m=(d<13)&~oz;print('Becken h Quantile',np.quantile(h[m],[.05,.25,.5,.75]).round(3),'11:',round(float(dg(P[10],c)),1),'12:',round(float(dg(P[11],c)),1),'20:',round(float(dg(P[19],c)),1))
lev=float(np.quantile(h[(d<9)&~oz],.45));see=(d<8.2)&~oz&(dg(S,P[10])>1.1)
lev=max(lev,.555);h[see]=np.minimum(h[see],lev-.03-.05*np.clip(1-d[see]/8.2,0,1));fi[see]=lev
u=(d>=8.2)&(d<10)&~oz&(h<lev+.004);h[u]=lev+.004+.01*(d[u]-8.2)
z_=dg(S,c)*welle(c,.12,2.3);zb=z_<1.9;h[zb]=np.maximum(h[zb],lev+.42*(1-z_[zb]/1.9)**.9);fi[zb]=np.maximum(fi[zb],h[zb])
ws=((fi-h)>.006)&~oz;print('Kratersee km2',round((see&ws).sum()*km),'Seespiegel',round(lev,3))
# kleine Krater
co=np.degrees(cKDTree(S[oz]).query(S)[0]);dP=np.min([dg(S,p) for p in P],0);V=np.concatenate([np.array(v) for k,v in D['v'].items() if not set(map(int,k.split('-')))&{1,15,34,17,28}]);dv=np.degrees(cKDTree(V).query(S)[0])
liste=[];cand=rng.permutation(np.where(~oz)[0])
for i in cand:
    if len(liste)>=16:break
    r=[4.2,3.4,2.9,2.6,2.3,2.1,2.,1.8,1.7,1.6,1.5,1.4,1.4,1.3,1.3,1.2][len(liste)]
    if co[i]<r+1.5 or dP[i]<r+2 or dv[i]<r+.5:continue
    j=np.array(t.query_ball_point(S[i],math.radians(r*1.25)))
    if E[j].max()>.16 or ws[j].any() or h[j].max()>.75 or any(dg(S[i],S[q])<14 for q,_ in liste):continue
    liste.append((i,r))
kl=[]
for q,(i,r) in enumerate(liste):
    d=dg(S,S[i])*welle(S[i],.045,q);j=np.where(d<r*1.7)[0];x=d[j]/r;b=float(np.median(h[j]));hr=.05+.022*r
    neu=np.where(x<1,b-hr*.9+hr*1.9*x**3.2,b+hr*np.exp(-(x-1)/.22));g=np.clip((1.7-x)/.5,0,1);alt=h[j];h[j]=np.where(x<1.05,neu,np.maximum(alt,alt*(1-g)+np.maximum(alt,neu)*g))
    if r>2:
        o=x<.2;h[j[o]]=np.maximum(h[j[o]],b-hr*.3+hr*.9*(1-x[o]/.2))
    h[j]=np.maximum(h[j],.012);A[j[x<1.02]]=0;fi[j]=h[j];feucht=Z['rg'][i]>950
    if feucht or q%5==1:
        o=j[(x<.75)&(h[j]<b-hr*.45)];fi[o]=b-hr*.45
    kl.append([[round(float(v),3) for v in S[i]],r,bool(feucht)])
print('kleine Krater',[(round(math.degrees(math.asin(S[i][2]))),round(math.degrees(math.atan2(S[i][1],S[i][0]))),round(r*2*45.4),'See' if k[2] else '') for (i,r),k in zip(liste,kl)])
Z.update(h=h,fi=fi,A=A);np.savez('netz.npz',**Z)
