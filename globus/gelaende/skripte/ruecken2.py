import json,math,numpy as np
from scipy.spatial import cKDTree
Z=dict(np.load('netz.npz'));S,h,oz,A,rec,E,can,fi,nb=[Z[k] for k in('S','h','oz','A','rec','E','can','fi','nb')];t=cKDTree(S);D=json.load(open('dat_v16.json'));P=np.array([w['p'] for w in D['w']]);dg=lambda a,b:np.degrees(np.arccos(np.clip(a@b,-1,1)))
V=lambda la,lo:np.array([math.cos(math.radians(la))*math.cos(math.radians(lo)),math.cos(math.radians(la))*math.sin(math.radians(lo)),math.sin(math.radians(la))])
def lauf(i,m=3000):
    w=[int(i)]
    while not oz[w[-1]] and rec[w[-1]]!=w[-1] and len(w)<m:w.append(int(rec[w[-1]]))
    return w
def dick(la,lo,r=2.2):
    j=np.array(t.query_ball_point(V(la,lo),math.radians(r)));j=j[~oz[j]&(A[j]>0)];return j[np.argmax(E[j])]
L=json.load(open('lauf.json'));alt={k:list(v) for k,v in L.items()}
w=lauf(dick(6,-80,3));L['Trockenfluss']=w
for q,z in((48,V(7,-85.5)),(44,V(7.5,-97)),(41,V(2,-101.3))):P[q-1]=S[w[int(np.argmin(dg(S[w],z)))]]
g=np.where(can&(E>14)&(~can[rec]))[0][0];w=lauf(g);L['Quellfluss']=w;P[18]=S[w[int(np.argmin(np.abs(dg(S[w],S[g])-1.3)))]]
for q,z in((10,P[9]),(25,P[24])):P[q-1]=S[w[int(np.argmin(dg(S[w],z)))]]
see=((fi-h)>.006)&~oz;s7=np.where(see&(dg(S,P[6])<4))[0];uf=np.unique(nb[s7]);uf=uf[~see[uf]];P[6]=S[uf[np.argmin(dg(S[uf],P[6]))]]
for k in('Trockenfluss','Quellfluss'):
    o=np.array([i for i in alt[k] if i not in set(L[k]) and not oz[i]]);A[o]=np.minimum(A[o],E[o]*8264)
    n_=np.array([i for i in L[k] if not oz[i]]);A[n_]=np.maximum(A[n_],E[n_]*8264)
json.dump(L,open('lauf.json','w'));Z['A']=A;Z['P']=P;np.savez('netz.npz',**Z)
for i,x in enumerate(D['w']):x['p']=[float(v) for v in P[i]]
json.dump(D,open('dat_v16.json','w'));print('min',min(np.sort(dg(P,x))[1] for x in P),[ (q,round(math.degrees(math.asin(P[q-1][2]))),round(math.degrees(math.atan2(P[q-1][1],P[q-1][0])))) for q in(48,44,41,19,10,25,7)])
