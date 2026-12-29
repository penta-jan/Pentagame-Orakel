import json,itertools,numpy as np
D=json.load(open('v31_sicher/daten_v27.json'));P={w['n']:np.array(w['p'])/np.linalg.norm(w['p']) for w in D['w']}
ll=lambda p:(np.degrees(np.arcsin(p[2])),np.degrees(np.arctan2(p[1],p[0])));xyz=lambda a,b:np.array([np.cos(np.radians(a))*np.cos(np.radians(b)),np.cos(np.radians(a))*np.sin(np.radians(b)),np.sin(np.radians(a))])
from scipy.spatial import cKDTree
Z=np.load('sandmeer.npz');S=np.load('netz.npz')['S'];tn=cKDTree(S[~Z['m']])
print({n:np.round(ll(P[n]),1) for n in(1,15,17,28,34,2,7,8,21,42,47,18,13)},{n:round(float(np.degrees(tn.query(P[n])[0])),1) for n in(1,15,17,28,34)})
def rand(k,q):   # Kuestenpunkt
    v=np.array(D['v'][k]);v/=np.linalg.norm(v,axis=1)[:,None];return v[q]
sm=D['sm'];F={'20c':rand('17-20',sm['17-20'][-1][1]),'11c':rand('1-11',sm['1-11'][-1][1]),'12c':rand('8-12',sm['8-12'][-1][1]),'13c':rand('13-15',sm['13-15'][0][0])}
K=[(17,7),(17,'20c'),(17,8),(1,2),(1,'11c'),(1,42),(34,2),(34,7),(34,8),(15,21),(15,42),(15,'13c'),(28,21),(28,47),(28,2),(8,'12c'),(7,8),(2,7),(42,47),(8,42)]
def cross(a,b,c,d):
    n1=np.cross(a,b);n2=np.cross(c,d);x=np.cross(n1,n2);x/=np.linalg.norm(x)+1e-12
    for s in(1,-1):
        y=x*s
        if all(np.dot(np.cross(u,y),n)>1e-6 and np.dot(np.cross(y,v),n)>1e-6 for u,v,n in((a,b,n1),(c,d,n2))):return True
    return False
def wert(Q):
    G=lambda q:F[q] if isinstance(q,str) else Q.get(q,P[q])
    c=sum(cross(G(a),G(b),G(e),G(f)) for (a,b),(e,f) in itertools.combinations(K,2) if not {a,b}&{e,f})
    s=0;m=9
    for o in(1,15,17,28,34):   # Abstand fremder Wege zur Oase
        for a,b in K:
            if o in(a,b):continue
            l=G(a)+(G(b)-G(a))*np.linspace(0,1,40)[:,None];l/=np.linalg.norm(l,axis=1)[:,None];d=np.degrees(np.arccos(np.clip((l@G(o)).max(),-1,1)));m=min(m,d);s+=max(0,5.2-d)*.6
    return c+s,c,m
print('jetzt',wert({}))
r=[]
a1,a17,a34=ll(P[1]),ll(P[17]),ll(P[34])
for d34 in np.arange(3,13,2):
  for e34 in(-3,0,3):
    for d17,e17 in itertools.product((-1.5,-3,-5),(-8,-4,0,3)):
      for d1,e1 in itertools.product((-2,-4,-6,-8),(-2,-4,-6,-8)):
        Q={34:xyz(a34[0]+d34,a34[1]+e34),17:xyz(a17[0]+d17,a17[1]+e17),1:xyz(a1[0]+d1,a1[1]+e1)}
        n=[np.degrees(np.arccos(Q[x]@Q.get(y,P[y]))) for x,y in((34,17),(1,34),(1,28),(1,15),(17,1))]
        if min(n)<9.5 or np.degrees(tn.query(Q[17])[0])<5.2:continue
        w=wert(Q);r.append((w[0]+.05*(abs(d34)+abs(d17)+abs(e17)+abs(d1)+abs(e1)),w[1],round(float(w[2]),1),d34,e34,d17,e17,d1,e1))
r.sort();[print(x) for x in r[:12]]
