import json,math,numpy as np
from scipy.spatial import cKDTree
Z=np.load('netz.npz');S,oz,A,E,can,rec=[Z[k] for k in('S','oz','A','E','can','rec')];t=cKDTree(S);D=json.load(open('neu.json'));dg=lambda a,b:np.degrees(np.arccos(np.clip(a@b,-1,1)));out={}
for k,v in D['v'].items():
    a,b=map(int,k.split('-'))
    if not {a,b}&{1,15,34}:continue
    ke=a if a in(1,15,34) else b;v=np.array(v);v=v if a==ke else v[::-1]
    u=[(i+f,p+(q-p)*f) for i,(p,q) in enumerate(zip(v[:-1],v[1:])) for f in np.linspace(0,1,8,endpoint=False)];g=[]
    for i,x in u:
        x=x/np.linalg.norm(x);r=np.array(t.query_ball_point(x,.0055));r=r[A[r]>0]
        if len(r) and E[r].max()>.09 and (not g or i-g[-1][0]>3):g.append((i,round(float(E[r].max()),2),bool(can[r].any()),[round(float(c),3) for c in x]))
    out[k]=(ke,len(v),g);print(k,'Punkte',len(v),[(round(i,1),e,c) for i,e,c,_ in g])
json.dump(out,open('tun.json','w'))
