import json,numpy as np,itertools,yaml
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
Z=np.load('netz.npz');S,h,nb=Z['S'],Z['h'],Z['nb'];n=len(S);t=cKDTree(S)
D=json.load(open('/home/claude/reise/daten_v27.json'));O={w['n']:np.array(w['p'])/np.linalg.norm(w['p']) for w in D['w']};nm={w['n']:w['t'] for w in D['w']}
H=[3,5,6,9,14,16,22,24,30,31,33,35,49,50,55,56,59,60]
sea=h<0
print('Meer',sea.mean())
I=np.repeat(np.arange(n),nb.shape[1]);J=nb.ravel();ok=J>=0;I,J=I[ok],J[ok];ok=sea[I]&sea[J];I,J=I[ok],J[ok]
# groesstes Meer
from scipy.sparse.csgraph import connected_components
G=csr_matrix((np.linalg.norm(S[I]-S[J],axis=1),(I,J)),shape=(n,n))
_,lab=connected_components(G,directed=False);big=np.bincount(lab[sea]).argmax();idx=np.where(lab==big)[0];T=cKDTree(S[idx])
s={};
for q in H:
    d,i=T.query(O[q]);s[q]=idx[i]
    if d*2600>120:print('weit vom Meer',q,round(d*2600))
A=dijkstra(G,directed=False,indices=[s[q] for q in H])
W=yaml.safe_load(open('/home/claude/reise/wege.yaml'))['wege']
rows=[]
for a,b in itertools.combinations(range(len(H)),2):
    km=A[a,s[H[b]]]*2600*.96
    via=[H[c] for c in range(len(H)) if c not in(a,b) and A[a,s[H[c]]]+A[c,s[H[b]]]<1.05*A[a,s[H[b]]]]
    rows.append((km,H[a],H[b],f'{H[a]}-{H[b]}' in W,via))
for km,a,b,da,via in sorted(rows):
    if km<6000:print(round(km),a,b,('DA %s %d'%(W[f"{a}-{b}"]['art'],W[f"{a}-{b}"]['km'])) if da else '--','ueber' if via else '',via or '')
