import json,math,numpy as np
from scipy.spatial import cKDTree
import scipy.sparse as sp,scipy.sparse.csgraph as cg
Z=dict(np.load('netz_ohne_seen.npz'));S,h,oz,A,rec,fi,rg,nb=[Z[k] for k in('S','h','oz','A','rec','fi','rg','nb')];n,K=nb.shape;R=2600.;zelle=4*math.pi*R*R/n
D=json.load(open('dat_v11.json'));P=np.array([w['p'] for w in D['w']]);art=[w['a'] for w in D['w']];dg=lambda a,b:np.degrees(np.arccos(np.clip(a@b,-1,1)))
kn=np.where(~oz)[0];o=kn[np.argsort(-fi[kn])];E=np.zeros(n);E[kn]=1
for i in o:
    if rec[i]!=i:E[rec[i]]+=E[i]
kinder=np.argsort(rec,kind='stable');rs=rec[kinder];a0=np.searchsorted(rs,np.arange(n));a1=np.searchsorted(rs,np.arange(n),'right')
t=cKDTree(S);nk=np.degrees(t.query(P,k=1)[0]);dP=np.degrees(cKDTree(P).query(S)[0]);coast=np.degrees(cKDTree(S[oz]).query(S)[0])
def stau(s,ziel):
    # Zufluesse von s, vom tiefsten her fluten
    import heapq
    q=[(max(fi[s],h[s]),s)];lev=q[0][0];z=[];ges={s}
    while q and len(z)<ziel:
        f,i=heapq.heappop(q);lev=max(lev,f);z.append(i)
        for c in kinder[a0[i]:a1[i]]:
            if c!=i and c not in ges:ges.add(c);heapq.heappush(q,(max(fi[c],h[c]),c))
    return np.array(z),lev
rng=np.random.default_rng(12);cand=np.where((~oz)&(E*zelle>.10e6)&(coast>3)&(dP>1.3))[0];cand=rng.permutation(cand)[:2600];lis=[]
for s in cand:
    w=np.clip((math.log(rg[s])-math.log(350))/2.2,.12,1);ziel=int(np.clip(rng.lognormal(math.log(330),.6)*(.4+.9*w),90,1500));z,lev=stau(s,ziel)
    if len(z)<ziel:continue
    tief=lev-h[s];
    if tief>.16 or dP[z].min()<.95:continue
    m=S[z].mean(0);m/=np.linalg.norm(m);r=np.degrees(np.arccos(np.clip(S[z]@m,-1,1)));komp=math.sqrt(len(z)*zelle/math.pi)/(R*math.radians(r.max()))
    na=dP[z].min();lis.append((komp*1.6-tief*5+.9*math.exp(-((na-1.2)/1.2)**2)+.5*w,s,z,lev,tief,komp,na,m))
lis.sort(key=lambda x:-x[0]);wahl=[]
for x in lis:
    if x[5]<.33:continue
    if all(dg(x[7],y[7])>11 for y in wahl):wahl.append(x)
    if len(wahl)>=16:break
s2=np.zeros(n,bool)
for x in wahl:
    z=x[2];s2[z]=True;h[z]=np.minimum(h[z],x[3]-.02);fi[z]=x[3]
# Loecher (Inselchen) lassen, Spruenge ok
see=((fi-h)>.006)&~oz;print('Seen',len(wahl),'Seeflaeche %',round(see.sum()/(~oz).sum()*100,2))
ls=[]
for x in wahl:
    q=int(np.argmin([dg(S[x[2]],p).min() for p in P]));ls.append([[round(float(v),4) for v in x[7]],round(len(x[2])*zelle),q+1,round(float(dg(S[x[2]],P[q]).min()),1)]);print('  ',round(len(x[2])*zelle),'km2, Breite',round(math.degrees(math.asin(x[7][2]))),'naechste Kulisse',q+1,D['w'][q]['t'],round(x[6],1),'Grad, Regen',round(rg[x[1]]),'komp',round(x[5],2),'tief',round(x[4],2))
json.dump(ls,open('seen.json','w'));Z['h']=h;Z['fi']=fi;np.savez('netz.npz',**Z)
