import json,numpy as np
D=json.load(open('/home/claude/globus/daten.json'));A=np.load('/tmp/g/land2.npy',allow_pickle=True).item()
D['sm'].pop('47-48',None)
for k in('47-48','26-27'):D['v'][k]=[list(map(float,p)) for p in A[k]]
json.dump(D,open('/tmp/vorschau/daten.json','w'))
