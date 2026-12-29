src=open('zonenbild.py').read();i=src.index("# Kreuzungen des Passwegs");exec("import json,numpy as np,itertools\nD=json.load(open('neu.json'))\n"+src[i:src.index("LW=[e")])
TOa=json.load(open('/tmp/touren.json'));al=[tuple(e) for e in TOa['E']+TOa['S'] if 'Kessel' not in(art[e[0]],art[e[1]])]
X=[(e,f) for e,f in itertools.combinations(al,2) if not set(e)&set(f) and kr(v[e],v[f])];print(len(X),'Kreuzungen mit Seewegen');json.dump(X,open('X.json','w'))
