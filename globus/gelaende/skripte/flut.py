import json,numpy as np
from scipy.spatial import cKDTree
Z=np.load('netz.npz');t=cKDTree(Z['S']);D=json.load(open('/home/claude/globus/daten.json'));r=[]
for k,v in D['v'].items():
    if set(map(int,k.split('-')))&{1,15,34}:
        i=t.query(np.array(v))[1]
        if any(e[2]==2 for e in D['e'][int(k.split('-')[0])-1] if e[0]==int(k.split('-')[1])):r.append((float(np.exp(np.log(Z['rg'][i]).mean())),k))
r.sort(reverse=True);print([(round(a),k) for a,k in r]);json.dump([k for a,k in r[:3]],open('flut.json','w'))
