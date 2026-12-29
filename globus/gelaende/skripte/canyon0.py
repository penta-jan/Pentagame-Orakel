import json,math,numpy as np
from scipy.spatial import cKDTree
Z=np.load('netz.npz');S,h,oz,A,rec,fi=[Z[k] for k in('S','h','oz','A','rec','fi')];n=len(S);R=2600.;zelle=4*math.pi*R*R/n
D=json.load(open('/home/claude/globus/daten.json'));P=np.array([w['p'] for w in D['w']]);art=[w['a'] for w in D['w']];dg=lambda a,b:np.degrees(np.arccos(np.clip(a@b,-1,1)))
kn=np.where(~oz)[0];o=kn[np.argsort(-fi[kn])];E=np.zeros(n);E[kn]=zelle/1e6
for i in o:
    if rec[i]!=i:E[rec[i]]+=E[i]
np.save('einzug.npy',E)
coast=np.degrees(cKDTree(S[oz]).query(S)[0]);t=cKDTree(S);ll=lambda v:(round(math.degrees(math.asin(v[2]))),round(math.degrees(math.atan2(v[1],v[0]))))
mu=np.where((~oz)&oz[rec])[0];mu=mu[np.argsort(-E[mu])][:4]
ord_=np.argsort(rec,kind='stable');rs=rec[ord_]
for m in mu:
    z=[m]
    while True:
        a,b=np.searchsorted(rs,[z[-1],z[-1]+1]);c=[x for x in ord_[a:b] if x!=z[-1] and not oz[x]]
        if not c:break
        z.append(max(c,key=lambda x:E[x]))
    z=z[::-1];dl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(S[z],axis=0),axis=1))]*R
    print('Fluss Muendung',ll(S[m]),'Laenge',round(dl[-1]))
    for q in np.linspace(0,len(z)-1,16).astype(int):
        i=z[q];k=int(np.argmin(dg(P,S[i])));um=t.query_ball_point(S[i],math.radians(1.8));print('  km',round(dl[q]),ll(S[i]),'Einzug',round(E[i],2),'Hoehe',round(h[i],3),'Umland (Median, 90%)',round(float(np.median(h[um])),3),round(float(np.quantile(h[um],.9)),3),'Kueste',round(coast[i],1),'nah',k+1,round(float(dg(P[k],S[i])),1))
KE=[1,15,17,28,34]
for k,v in D['v'].items():
    a,b=map(int,k.split('-'))
    if {a,b}&{1,15,34}:
        v=np.array(v);u=np.concatenate([np.linspace(p,q,8,endpoint=False) for p,q in zip(v[:-1],v[1:])]);j=t.query(u)[1];g=[];
        for x in j:
            r=t.query_ball_point(S[x],.0055);e=max(E[y] for y in r)
            if e>.12 and (not g or dg(S[g[-1][0]],S[x])>3):g.append((x,round(float(e),2)))
        print('Tunnel',k,[(ll(S[x]),e) for x,e in g])
