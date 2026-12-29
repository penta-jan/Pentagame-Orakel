import json,math,numpy as np
from scipy.spatial import cKDTree
Z=dict(np.load('netz_v14.npz'));S,h,oz,A,rec,fi,E=[Z[k] for k in('S','h','oz','A','rec','fi','E')];A=A.copy();n=len(S);la=np.degrees(np.arcsin(S[:,2]));lo=np.degrees(np.arctan2(S[:,1],S[:,0]))
D=json.load(open('dat_v12.json'));P=np.array([w['p'] for w in D['w']]);dg=lambda a,b:np.degrees(np.arccos(np.clip(a@b,-1,1)));see=((fi-h)>.006)&~oz
weg=(lo>8.5)&(lo<34)&(la>1)&(la<19.5)&~see&~oz;print('entfernt',(weg&(A>260)).sum());A[weg]=0
print('7:',la[cKDTree(S).query(P[6])[1]],lo[cKDTree(S).query(P[6])[1]],'8:',math.degrees(math.asin(P[7][2])),math.degrees(math.atan2(P[7][1],P[7][0])),'17',math.degrees(math.asin(P[16][2])),math.degrees(math.atan2(P[16][1],P[16][0])),'40',math.degrees(math.asin(P[39][2])),math.degrees(math.atan2(P[39][1],P[39][0])))
r=(A>260)&~oz&(lo>-20)&(lo<16)&(la>14)&(la<36);i=np.where(r&(E>.02))[0];d=dg(S[i],P[7])
for q in i[np.argsort(d)][:3]:print('naechster Flusspunkt',round(la[q],1),round(lo[q],1),'E',round(E[q],3),round(float(dg(S[q],P[7])),1))
# Trunkpunkt: wohin fliesst er
q=i[np.argmin(d)];w=[q]
while rec[w[-1]]!=w[-1] and len(w)<400 and not Z['can'][w[-1]]:w.append(rec[w[-1]])
print('Lauf bis Schlucht',[(round(la[x]),round(lo[x]),round(E[x],2)) for x in w[::12]],'letzter',round(la[w[-1]],1),round(lo[w[-1]],1))
Z['A']=A;np.savez('netz.npz',**Z);np.save('kanu8.npy',np.array([q]))
# Zufluesse im Sumpf mit hoechstem Punkt Richtung 40
ch=r.copy();enden=[x for x in np.where(ch)[0] if not (ch&(rec==x)).any()] if ch.sum()<4000 else []
print('Quellen',sorted([(round(la[x]),round(lo[x]),round(float(dg(S[x],P[39])),1)) for x in enden],key=lambda t:t[2])[:8])
