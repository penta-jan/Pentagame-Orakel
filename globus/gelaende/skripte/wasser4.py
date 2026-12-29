import json,math,pickle,numpy as np
Z=np.load('netz.npz');S,h,oz=Z['S'],Z['h'],Z['oz'];G=np.load('wasser3.npz')['G'];M=G.mean(0);B,ZU=pickle.load(open('wasser3.pkl','rb'));T=np.load('wasser.npz')['T']
N=json.load(open('/home/claude/globus/namen.json'));D=json.load(open('/home/claude/globus/daten.json'));R=1300;P=np.array([w['p'] for w in D['w']]);nm={w['n']:w['t'] for w in D['w']}
pr={}
for i,(c,_) in B.items():
    # Abfluss glaetten: flussab nie kleiner als oberhalb
    q=np.maximum.accumulate(M[c][::-1])[::-1];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(S[c],axis=0),axis=1))]*R
    H=np.maximum(h[c]*2000-24,0)
    # Tal: Fluss liegt nie hoeher als das niedrigste Stueck oberhalb
    H=np.minimum.accumulate(H[::-1])[::-1];pr[i]=(c,q,s,H)
print('== Kulissen')
aus={}
for w in D['w']:
    p=np.array(w['p']);b=[]
    for i,(c,q,s,H) in pr.items():
        d=np.arccos(np.clip(S[c]@p,-1,1))*R;k=int(d.argmin());x=G[:,c[k]]
        if d[k]<130:b.append((round(float(d[k])),'F%d'%i,N['F'][i-1][2],round(float(q[k])),'min/max',round(float(x.min()/x.mean()),2),round(float(x.max()/x.mean()),1)))
    j=np.where((S@p>math.cos(25/R))&~oz)[0]
    print(w['n'],w['t'],'|',w['a'],'|',sorted(b)[:3],'| Bach nahebei max',round(float(np.percentile(M[j],97))) if len(j) else '-','Regen',round(float(Z['rg'][j].mean())) if len(j) else '-','T',round(float(T[:,j].mean(1).min())) if len(j) else '-',round(float(T[:,j].mean(1).max())) if len(j) else '-')
print('== Gefaelle')
E=[]
for i,(c,q,s,H) in pr.items():
    x=0
    while x<len(c)-1:
        y=min(len(c)-1,int(np.searchsorted(s,s[x]+25)));dz=H[y]-H[x]
        if dz>60:E.append((dz*q[x],i,round(float(s[x])),round(float(dz)),round(float(q[x])),c[x]))
        x=max(y,x+1)
E.sort(reverse=True)
for e in E[:45]:
    a=np.degrees(np.arccos(np.clip(P@S[e[5]],-1,1)))*R*math.pi/180;o=np.argsort(a)[:2]
    print('F%d %s km %d ab Muendung, Fall %d m auf 25 km, Q %d'%(e[1],N['F'][e[1]-1][2],e[2],e[3],e[4]),[(int(k)+1,nm[int(k)+1],round(float(a[k]))) for k in o])
