import json,math,numpy as np
from scipy.spatial import cKDTree
Z=np.load('netz.npz');S,h,oz,rec,fi=[Z[k] for k in('S','h','oz','rec','fi')];W=np.load('wasser.npz');F,E=W['F'],W['E'];M=F.mean(0);t=cKDTree(S);sm=np.load('sandmeer.npz')['m']
N=json.load(open('/home/claude/globus/namen.json'));D=json.load(open('/home/claude/globus/daten.json'));R=1300
FP=[]
for i,f in enumerate(N['F']):
    P=np.array(f[3]);P/=np.linalg.norm(P,axis=1)[:,None];q=[]
    for p in P:
        j=np.array(t.query_ball_point(p,.007));j=j[~oz[j]];q.append(j[np.argmax(M[j])] if len(j) else t.query(p)[1])
    q=np.array(q);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]*R
    FP.append((P,q,L));print('F%d %-22s'%(i+1,f[2]),'Laenge',round(L[-1]),'km  Q entlang',[round(float(M[k])) for k in q[np.linspace(0,len(q)-1,9).astype(int)]],' h',[round(float(h[k])*2000) for k in q[np.linspace(0,len(q)-1,6).astype(int)]])
print()
for w in D['w']:
    p=np.array(w['p']);b=[]
    for i,(P,q,L) in enumerate(FP):
        d=np.arccos(np.clip(P@p,-1,1))*R;k=int(d.argmin())
        if d[k]<40:b.append((round(float(d[k])),'F%d'%(i+1),N['F'][i][2],round(float(M[q[k]])),round(float(F[:,q[k]].min())),round(float(F[:,q[k]].max()))))
    if b:print(w['n'],w['t'],w['a'],sorted(b))
