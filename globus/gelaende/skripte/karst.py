import json,math,numpy as np
from scipy.spatial import cKDTree
Z=dict(np.load('netz_mit_seen.npz'));S,h,oz,A,rec,fi=[Z[k] for k in('S','h','oz','A','rec','fi')];n=len(S);E=np.load('einzug.npy')
D=json.load(open('dat_v12.json'));P=np.array([w['p'] for w in D['w']]);dg=lambda a,b:np.degrees(np.arccos(np.clip(a@b,-1,1)))
KE=[0,14,16,27,33];dk=np.min([dg(S,P[q]) for q in KE],0);coast=np.degrees(cKDTree(S[oz]).query(S)[0])
A=A.copy();weg=(dk<11)&(E<2.2)&~oz;A[weg]=0;see=((fi-h)>.006)&~oz&(dk<11);h[see]=fi[see]
can=(~oz)&(E>1.2)&(coast>24)&~weg&(rec!=np.arange(n))
Z.update(A=A,h=h,can=can,E=E);np.savez('netz.npz',**Z);print('Schluchtpunkte',can.sum(),'Laenge km',round(float(np.linalg.norm(S[can]-S[rec[can]],axis=1).sum()*2600)),'verschwundene Flusspunkte',int((weg&(E>.03)).sum()))
ls=json.load(open('seen.json'));ls=[x for x in ls if min(dg(np.array(x[0]),P[q]) for q in KE)>11];json.dump(ls,open('seen.json','w'));print('Seen',len(ls))
