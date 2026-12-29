import json,re,sys
N=json.load(open('namen_v27.json'));neu={}
for l in open('/mnt/user-data/uploads/7b7e67d2-attachment.txt',encoding='utf-8'):
    m=re.search(r'\b([LGMKDIFCSVWTX]\d+) (\S.*?)\s*$',l)
    if m:neu[m[1]]=m[2]
print(len(neu),'Namen in der Liste')
nam=lambda c:N[c[0]][int(c[1:])-1]
d={}
for c,t in neu.items():
    e=nam(c)
    if (e[2] or '')!=t:d[c]=(e[2],t,e[1],bool(e[0]))
for c,x in d.items():print(c,x)
alt={g+str(i+1):e[2] for g in 'LGMKDIFCSVWT' for i,e in enumerate(N[g]) if e[0] and e[2]}
print('fehlen in der Liste:',{c:t for c,t in alt.items() if c not in neu})
print({k:v for k,v in N.items() if not isinstance(v,list)} if len(str(N.get('alt','')))<600 else list(N))
