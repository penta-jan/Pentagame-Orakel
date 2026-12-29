import json,numpy as np
from scipy.spatial import cKDTree
Z=np.load('/tmp/g/netz.npz');S=Z['S'];oz=Z['oz'];t=cKDTree(S)
D=json.load(open('/home/claude/globus/daten.json'))
for k,v in D['v'].items():
    if D['n'][k][1]!=1 or 'Fluss' in D['n'][k][0]:continue
    p=np.array(v,float)[:,:3];q=np.concatenate([a+(b-a)*np.linspace(0,1,8,endpoint=False)[:,None] for a,b in zip(p[:-1],p[1:])]);q/=np.linalg.norm(q,axis=1)[:,None]
    l=~oz[t.query(q)[1]];e=np.degrees(np.minimum(np.linalg.norm(q-q[0],axis=1),np.linalg.norm(q-q[-1],axis=1)));m=l&(e>1.5)
    if m.any():
        r=q[m];la=np.degrees(np.arcsin(r[:,2]));lo=np.degrees(np.arctan2(r[:,1],r[:,0]));print(k,m.sum(),'Breite',la.min().round(1),la.max().round(1),'Laenge',lo.min().round(1),lo.max().round(1),'Abstand Ende',e[m].max().round(1))
