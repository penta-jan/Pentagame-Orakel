import json,sys,numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
sys.path.insert(0,'/home/claude/reise');sys.argv=['x']
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import reise as R
Z=np.load('netz.npz');S,h,nb,oz=[Z[k] for k in('S','h','nb','oz')];sm=np.load('sandmeer.npz');M=sm['m'];m=M&(sm['oase']==0);vg=np.load('veg.npz')['v'].copy();n=len(S)
D=json.load(open('/home/claude/globus/daten.json'));P=np.array([w['p'] for w in D['w']]);P/=np.linalg.norm(P,axis=1)[:,None];t=cKDTree(S)
A=4*np.pi*1300**2/n;land=~oz&~m
VG=['eis','tundra','wald','wald','wald','urwald','wald','steppe','steppe','wueste','bergweide','sumpf','kultur','lava','wueste','wueste']
di_=dict(eis=0,tundra=.1,wald=2,urwald=2,steppe=2,wueste=.05,bergweide=2,sumpf=2,kultur=40,lava=.3)   # Einwohner je km2, Annahme
dich=np.array([di_[x] for x in VG])[np.clip(vg,0,15)]*land;dich[(sm['oase']>0)]=4
print('Land Mio km2',land.sum()*A/1e6,'Kultur',((vg==12)&land).sum()*A/1e6,'Einwohner Mio',dich.sum()*A/1e6)
# Frachtkosten je Tonne und km, See = 1 (vorindustrielles Verhaeltnis grob 1 : 4 : 25, Annahme)
kost=np.array([60,45,35,35,35,60,35,25,25,40,45,40,20,45,40,40.])[np.clip(vg,0,15)];kost[m]=5;kost[oz]=1
F=json.load(open('/home/claude/globus/namen.json'))['F'];f=np.vstack([(lambda q:q/np.linalg.norm(q,axis=1)[:,None])(np.concatenate([np.array(a)+(np.array(b)-np.array(a))*np.linspace(0,1,15)[:,None] for a,b in zip(e[3][:-1],e[3][1:])])) for e in F if len(e[3])>2]);fd=cKDTree(f).query(S)[0];kost[(fd<.003)&land]=5
I=np.repeat(np.arange(n),nb.shape[1]);J=nb.ravel();ok=J>=0;I,J=I[ok],J[ok];d=np.linalg.norm(S[I]-S[J],axis=1)*1300
w=d*(kost[I]+kost[J])/2+np.where(oz[I]!=oz[J],150.,0)+np.where(m[I]!=m[J],300.,0)
G=csr_matrix((w,(I,J)),shape=(n,n));q=t.query(P)[1];di=dijkstra(G,directed=False,indices=q)
dm=di.min(0);na=di.argmin(0);H=np.zeros(60)
for i in range(60):H[i]=(dich*A*np.exp(-di[i]/2500))[(na==i)].sum()
E=np.array([((dich*A)[(na==i)&(dm<6000)]).sum() for i in range(60)])
# Handelsnetz nach Frachtkosten
hf=[i for i,x in enumerate(D['w']) if x['a'] in('Küste','Insel')]
from scipy.sparse import coo_matrix
os_=oz[I]&oz[J];see=csr_matrix((d[os_],(I[os_],J[os_])),shape=(n,n));to=cKDTree(S[oz]);io_=np.where(oz)[0];qs=io_[to.query(P[hf])[1]]
ds=dijkstra(see,directed=False,indices=qs)[:,qs]
GK=dict(strasse=15,landstrasse=20,schotter=28,pfad=40,weglos=60,segelwagen=5,hinab=3.5,hinauf=7,beides=5,kanu=9,schlitten=22,fuss=40,schiff=1)
Kf=np.full((60,60),np.inf)
for k,v in R.WEGE.items():
    a,b=map(int,k.split('-'))
    if v['art']=='see':continue
    for x,y,u in((a,b,0),(b,a,1)):
        z=0
        for km,ge,st in v['abschnitte']:
            if ge=='fluss' and u and st in('hinab','hinauf'):st={'hinab':'hinauf','hinauf':'hinab'}[st]
            z+=km*.5*GK[st]*(1.6 if ge=='gebirge' else 1)
        if v['art']=='ueberfahrt' and {D['w'][a-1]['a'],D['w'][b-1]['a']}&{'Flusstal'}:z*=4   # Flussboote taugen nicht fuers Meer: umladen an der Muendung
        Kf[x-1,y-1]=z+150



import yaml,itertools
HA=yaml.safe_load(open('/home/claude/reise/handel.yaml'))['handel'];
import yaml
MK=yaml.safe_load(open('/home/claude/reise/markt.yaml'))
RE={'Drudien':[49,51,56,57,58,60],'Westien':[3,9,16,41,44,45,46,48],'Suedostien':[50,52,53,54],'Suedwestien':[10,19,25,35],'Nordostien':[4,22,23,31,32],'Nordwestien':[5,6,37,38,39],'Inseln':[14,24,30,33,55,59],'Steinmeer':[1,2,7,8,15,17,21,28,34,42,47],'Ostien':[29,36],'Transwuestien':[13,18],'Norderwald':[40,43],'Suedien':[11,12,20,26,27]}
G_=np.array([((dich*A)[na==i]).sum() for i in range(60)])
for r,l in RE.items():print(r,'Orte',sum(MK[n][1] for n in l),'Land Mio',round(sum(G_[n-1] for n in l)/1e6,1),[(n,D['w'][n-1]['t'],MK[n][1]) for n in sorted(l,key=lambda n:-MK[n][1])[:4]])
print(G_.sum()/1e6)
