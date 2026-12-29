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
for x,i in enumerate(hf):
    for y,j in enumerate(hf):
        if i!=j:Kf[i,j]=ds[x,y]+300

alt=np.load('markt.npz')['sc'];ALT=Kf.copy();hs=set(hf);erg={}
off=np.array([1-.7*{5:5,6:3,22:5,31:2,35:4}.get(i+1,0)/12 for i in range(60)])
for mei in(None,1000,1250,1500):
    Kf=ALT.copy()
    if mei:
        for x,i in enumerate(hf):
            for y,j in enumerate(hf):
                if i!=j and ds[x,y]/1.6>mei:Kf[i,j]=np.inf
                elif i!=j:Kf[i,j]=min(Kf[i,j],ds[x,y]+150)
    c,pr=dijkstra(Kf,return_predecessors=True);g=H/H.mean()+.05;tr=np.zeros(60);ei=np.zeros(60)
    for i in range(60):
        for j in range(60):
            if i==j:continue
            x=g[i]*g[j]/(1500+c[i,j])**1.3*1e-4;ei[i]+=x;k=pr[i,j]
            while k!=i and k>=0:tr[k]+=x;k=pr[i,k]
    tr/=ei.mean();e=ei/ei.mean();sc=(.40*H/H.mean()+.35*e+.25*np.minimum(tr,8))*off;erg[mei]=(sc,tr,e)
    if mei==1250:
        for u,v in((60,9),(60,3),(58,41),(50,9),(31,9),(31,60)):
            l=[v-1]
            while l[-1]!=u-1:l.append(pr[u-1,l[-1]])
            print('Weg',u,v,[q+1 for q in l[::-1]])
print('Nr  Umland | Punkte ohne Grenze,1000,1250,1500 | Durchgang ebenso | Rang bei 1250')
rg=np.argsort(np.argsort(-erg[1250][0]))+1
for i in np.argsort(-erg[1250][0]):
    print(i+1,D['w'][i]['t'],round(H[i]/H.mean(),2),'|',*[round(erg[q][0][i],2) for q in erg],'|',*[round(erg[q][1][i],1) for q in erg],'|',rg[i],D['w'][i]['si'])
np.savez('markt2.npz',**{str(k):np.array(v) for k,v in erg.items()})
