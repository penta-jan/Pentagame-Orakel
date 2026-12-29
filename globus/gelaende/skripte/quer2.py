import json,math,numpy as np
from scipy.spatial import cKDTree
Z=np.load('netz.npz');S,h,oz,A,rec,fi=[Z[k] for k in('S','h','oz','A','rec','fi')];n=len(S);lauf=json.load(open('lauf.json'));f='neu.json';D=json.load(open(f))
P=np.array([w['p'] for w in D['w']]);art=[w['a'] for w in D['w']];dg=lambda a,b:np.degrees(np.arccos(np.clip(a@b,-1,1)))
seg={}
for w in lauf.values():
    for i in range(len(w)-1):
        if not oz[w[i]]:seg[w[i]]=w[i+1]
th=np.quantile(A[~oz],.995)
for i in np.where((~oz)&(A>th))[0]:seg.setdefault(int(i),int(rec[i]))
seg={i:r for i,r in seg.items() if i!=r}
# Abstand zur Muendung und zur Quelle
def mund(i):
    d=0;c=0
    while i in seg and c<4000:d+=float(dg(S[i],S[seg[i]]));i=seg[i];c+=1
    return d
M={i:mund(i) for i in seg};auf={}
for i in sorted(seg,key=lambda i:-M[i]):
    r=seg[i];auf[r]=max(auf.get(r,0),auf.get(i,0)+M[i]-M.get(r,0))
I=np.array(list(seg));Rr=np.array([seg[i] for i in I]);a,b=S[I],S[Rr];nr_=np.cross(a,b);mid=cKDTree(a)
funde=[]
for k,v in D['v'].items():
    x,y=map(int,k.split('-'));t={art[x-1],art[y-1]}
    if t&{'Kessel','Vulkaninsel'} or [x,y] in [e[:2] for e in []]:continue
    if any(set(e)=={x,y} for e in json.load(open('/tmp/touren.json'))['S']):continue
    v=np.array(v);c=[]
    for p,q in zip(v[:-1],v[1:]):
        for j in mid.query_ball_point((p+q)/2,math.radians(1.2)):
            m=np.cross(p,q)
            if (nr_[j]@p)*(nr_[j]@q)<0 and (m@a[j])*(m@b[j])<0:c.append((I[j],nr_[j]@p>0))
    # aufeinanderfolgende Hin- und Rueckquerungen heben sich auf
    st=[]
    for i,s in c:
        if st and st[-1][1]!=s and dg(S[st[-1][0]],S[i])<9:st.pop()
        else:st.append((i,s))
    for i,s in st:
        if min(dg(S[i],P[x-1]),dg(S[i],P[y-1]))<1.0:continue
        fr=auf.get(i,0)/max(auf.get(i,0)+M[i],1e-6);
        if fr<.1:continue
        ty=0 if fr<.35 else 1 if fr<.85 else 2;funde.append((k,int(i),ty,round(fr,2)))
print(len(funde),'Querungen');orte=[];we={}
for k,i,ty,fr in funde:
    for o in orte:
        if o[1]==ty and dg(np.array(o[0]),S[i])<2.2:o[2].append(k);break
    else:orte.append([[round(float(q),3) for q in S[i]],ty,[k]])
    we.setdefault(k,set()).add(ty)
print({n_:sum(o[1]==j for o in orte) for j,n_ in enumerate(('Furt','Bruecke','Faehre'))});print([(k,i,t,q) for k,i,t,q in funde if t==2])
for k,i,ty,fr in funde:x,y=map(int,k.split('-'));print(k,art[x-1],art[y-1],('Furt','Bruecke','Faehre')[ty],fr,'Abstand',round(float(dg(S[i],P[x-1])),1),round(float(dg(S[i],P[y-1])),1),'node',i)
for o in []:print(('Furt','Bruecke','Faehre')[o[1]],o[2])
json.dump([orte,{k:sorted(v) for k,v in we.items()}],open('quer2.json','w'))
