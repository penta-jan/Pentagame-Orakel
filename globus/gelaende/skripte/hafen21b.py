import json,re,numpy as np
from scipy.spatial import cKDTree
B='/tmp/g/v28_sicher/';R_='/home/claude/reise/'
D=json.load(open(B+'daten_v27.json'));N=json.load(open(B+'namen_v27.json'));H=np.load('/tmp/g/hafen21.npy',allow_pickle=True).item();P,R=H['P'],H['R'];r4=lambda v:[[round(float(x),4) for x in p] for p in v]
L=lambda v:np.linalg.norm(np.diff(np.array(v,float),axis=0),axis=1).sum()*2600
V=D['v'];alt={k:V[k] for k in('15-21','26-28')}
K={w['n']:w for w in D['w']};K[21]['p']=r4([P])[0]
def flach(v):
    v=np.array(v,float);return v/np.linalg.norm(v,axis=1)[:,None]
w=flach(alt['15-21'])[:57];V['15-21']=r4(np.vstack([w,P]));D['sm']['15-21']=[[4,56]]
V['19-21']=r4(R[19][::-1]);V['20-21']=r4(R[20][::-1]);V['21-26']=r4(R[26])
s=flach(alt['26-28'])[73:];g=R[26][::-1];V['26-28']=r4(np.vstack([g,s]));o=len(g);D['sm']['26-28']=[[o,o+110-73]]
# Abschnitte der drei Landwege wie in wege_bau.py
b=open('/tmp/g/wege_bau.py').read();pre,rest=b.split("E={}\n",1);D0=json.loads(json.dumps(D));neu=('19-21','20-21','21-26');km={k:int(round(L(V[k]),-1)) for k in neu}
pre=pre.replace("D=json.load(open('/home/claude/globus/daten.json'))","D=D0");code=pre+"E={}\n"+rest.split("open('/home/claude/reise/roh.yaml'")[0]
for i in range(60):D0['e'][i]=[q for q in D0['e'][i] if f'{min(i+1,q[0])}-{max(i+1,q[0])}' in neu]
for i in range(60):
    for q in D0['e'][i]:k=f'{min(i+1,q[0])}-{max(i+1,q[0])}';q[3]=km[k];q[1]='wandern';q[2]=0
z=np.load('/tmp/g/sandmeer.npz');M_=z['m']&(z['oase']==0)
ns=dict(D0=D0);exec(code,ns);Z={re.match(r'  (\S+):',l).group(1):l for l in ns['out']}
for l in Z.values():print(l)
json.dump({k:l for k,l in Z.items()},open('/tmp/g/hafen21_seg.json','w'))
print('Meilen neu',{k:round(L(V[k])/2/1.609) for k in('15-21','19-21','20-21','21-26','26-28')},'Steinmeer 26-28 km',L(V['26-28'][o:o+38]),'15-21',L(V['15-21'][4:57]))
json.dump([D,N],open('/tmp/g/hafen21_dn.json','w'))
p=P;print('Planet Hoehe',90-np.degrees(np.arccos(p[0])),'Peilung',round(np.degrees(np.arctan2(*(lambda e,n:(np.array([1,0,0])@e,np.array([1,0,0])@n))((lambda e:e/np.linalg.norm(e))(np.cross([0,0,1.],p)),(lambda n:n/np.linalg.norm(n))(np.array([0,0,1.])-p[2]*p))))))
def br(b):
    b=np.array(K[b]['p']);e=np.cross([0,0,1.],p);e/=np.linalg.norm(e);n=np.array([0,0,1.])-p[2]*p;return round(float(np.degrees(np.arctan2(b@e,b@n)))%360)
print({b:br(b) for b in(15,19,20,26,28)})
