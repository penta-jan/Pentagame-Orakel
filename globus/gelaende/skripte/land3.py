import json,re,numpy as np,yaml
R_='/home/claude/reise/';D=json.load(open(R_+'daten_v27.json'));A=np.load('land2.npy',allow_pickle=True).item()
r4=lambda v:[[round(float(x),4) for x in p] for p in v];L=lambda v:np.linalg.norm(np.diff(np.array(v,float),axis=0),axis=1).sum()*2600;rd=lambda x:int(round(x,-1))
for k in('47-48','26-27'):D['v'][k]=r4(A[k])
D['sm'].pop('47-48',None)
D0=json.loads(json.dumps(D));ks=('47-48','26-27')
for k in ks:D0['n'][k][0]='Gebirgsweg'
for i in range(60):D0['e'][i]=[q for q in D0['e'][i] if f'{min(i+1,q[0])}-{max(i+1,q[0])}' in ks]
for i in range(60):
    for q in D0['e'][i]:q[1]='wandern';q[2]=0;q[3]=rd(L(D0['v'][f'{min(i+1,q[0])}-{max(i+1,q[0])}']))
b=open('wege_bau.py').read();pre,rest=b.split("E={}\n",1);pre=pre.replace("D=json.load(open('/home/claude/globus/daten.json'))","D=D0")
ns=dict(D0=D0);exec(pre+"E={}\n"+rest.split("open('/home/claude/reise/roh.yaml'")[0],ns)
for l in ns['out']:print(l)
print(yaml.safe_load(open(R_+'wege.yaml'))['wege']['47-48'])
for a,b_ in((47,48),(48,47),(26,27),(27,26)):print([e for e in D['e'][a-1] if e[0]==b_])
print(D['n']['47-48'],D['n']['26-27'])
json.dump(D,open('/tmp/g/daten_land3.json','w'),ensure_ascii=False)
q=np.load('land2.npy',allow_pickle=True).item()['26-27']
# Reihenfolge der Abschnitte auf 26-27 mit Seeeis
src=open('land2.py').read().split("A={}")[0];exec(src)
f=dicht(q,8);u=t.query(f)[1];l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(f,axis=0),axis=1))]*2600;VN={2:'wald',3:'wald',0:'eis',8:'steppe',77:'SEEEIS',88:'see'}
c_=np.where(eissee[u],77,np.where(blau[u],88,vg[u]));o=[]
for x,y,hh in zip(l,c_,h[u]*2000):
    n_=VN.get(int(y),str(y))
    if not o or o[-1][0]!=n_:o.append([n_,round(x),round(x),round(hh)])
    o[-1][2]=round(x)
print(o)
